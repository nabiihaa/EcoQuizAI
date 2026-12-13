import os
import json
import logging
from providers.base import BaseAIProvider
from schemas.quiz import QuizResponse, Question

logger = logging.getLogger(__name__)

class GeminiProvider(BaseAIProvider):
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY", "").strip()

    def generate_quiz(self, topic: str, difficulty: str, question_count: int) -> QuizResponse:
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY is missing from environment.")

        prompt = f"""You are an environmental science educator generating a structured quiz for EcoQuizAI.
Generate a {difficulty} level quiz on the topic "{topic}" with exactly {question_count} questions.

Strict Output Format:
Return ONLY valid JSON matching this exact structure:
{{
  "topic": "{topic}",
  "difficulty": "{difficulty}",
  "questions": [
    {{
      "id": 1,
      "question": "Clear question text?",
      "subtopic": "Subtopic name (e.g. Conservation Methods, Impact, Principles)",
      "options": [
        "Option 1",
        "Option 2",
        "Option 3",
        "Option 4"
      ],
      "correctAnswer": "Option 1",
      "explanation": "Short educational explanation."
    }}
  ]
}}
"""

        raw_text = None
        # Try google-genai SDK first
        try:
            from google import genai
            client = genai.Client(api_key=self.api_key)
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt,
                config={
                    'response_mime_type': 'application/json',
                }
            )
            raw_text = response.text
        except Exception as err:
            logger.warning(f"google-genai SDK failed: {err}. Attempting HTTP API request fallback.")
            import httpx
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={self.api_key}"
            payload = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"responseMimeType": "application/json"}
            }
            res = httpx.post(url, json=payload, timeout=20.0)
            res.raise_for_status()
            res_data = res.json()
            raw_text = res_data['candidates'][0]['content']['parts'][0]['text']

        if not raw_text:
            raise ValueError("Empty response from Gemini API.")

        # Clean JSON formatting
        raw_text = raw_text.strip()
        if raw_text.startswith("```json"):
            raw_text = raw_text[7:]
        if raw_text.startswith("```"):
            raw_text = raw_text[3:]
        if raw_text.endswith("```"):
            raw_text = raw_text[:-3]

        parsed = json.loads(raw_text.strip())
        return QuizResponse(**parsed)

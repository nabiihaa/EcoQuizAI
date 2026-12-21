import random

from providers.base import BaseAIProvider
from schemas.quiz import QuizResponse, Question
from utils.groq_client import GROQ_TEXT_MODELS, request_groq_json

AUDIENCE_GUIDELINES = {
    "kids": (
        "TARGET AUDIENCE: Kids & Pre-teens (Ages 8-12).\n"
        "- LANGUAGE: Extremely simple, friendly, everyday conversational words. ZERO chemical formulas (no CO2, CFC, CH4), no complex scientific jargon, and NO treaty dates or legal codes.\n"
        "- QUESTION FOCUS: Everyday, concrete things a child can see or relate to about the topic (e.g., for sustainable fashion: donating outgrown clothes, fixing a torn shirt, thrifting, avoiding throwing clothes in trash; for EVs: quiet battery-powered cars without tailpipe smoke).\n"
        "- DIFFICULTY CALIBRATION:\n"
        "  * beginner: Very intuitive, common sense questions that an 8-10 year-old can easily understand and answer from daily life.\n"
        "  * intermediate: Elementary concepts explained simply without heavy terminology.\n"
        "  * advanced: Simple cause-and-effect relationships a curious pre-teen can grasp."
    ),
    "teens": (
        "TARGET AUDIENCE: Teens & High-Schoolers (Ages 13-16).\n"
        "- LANGUAGE: Accessible, engaging secondary-school vocabulary. Standard science terms (solar energy, fossil fuels, greenhouse gases, fast fashion, battery recycling) are allowed, but avoid obscure university-level biochemistry or legislation.\n"
        "- QUESTION FOCUS: Practical real-world technology, lifestyle choices, product lifecycles, climate impact, and youth eco-decisions related directly to the topic.\n"
        "- DIFFICULTY CALIBRATION:\n"
        "  * beginner: Practical, relatable sustainability facts and everyday comparisons.\n"
        "  * intermediate: Core 8th-10th grade science and real-world system trade-offs.\n"
        "  * advanced: Multi-step environmental impacts and clean technology innovations."
    ),
    "adults": (
        "TARGET AUDIENCE: General Adults & University Learners (16+).\n"
        "- LANGUAGE: Practical, mature, and informative environmental literacy.\n"
        "- QUESTION FOCUS: Carbon footprints, energy efficiency, circular economy, supply-chain impacts, consumer responsibility, and sustainable systems directly tied to the topic.\n"
        "- DIFFICULTY CALIBRATION:\n"
        "  * beginner: Practical, common-sense adult sustainability decisions. DO NOT test obscure memory trivia like treaty ratification years or article numbers.\n"
        "  * intermediate: Life-cycle analysis, supply-chain emissions, clean technology transitions.\n"
        "  * advanced: Environmental economics, regulatory frameworks, and complex ecological feedback loops."
    )
}

class GroqProvider(BaseAIProvider):
    def generate_quiz(self, topic: str, difficulty: str = "beginner", question_count: int = 5, learning_goal: str = "General Awareness", target_audience: str = "teens") -> QuizResponse:
        audience_key = (target_audience or "teens").lower().strip()
        audience_rules = AUDIENCE_GUIDELINES.get(audience_key, AUDIENCE_GUIDELINES["teens"])

        prompt = f"""You are a top-tier environmental educator creating an interactive quiz for EcoQuizAI.
Generate a {difficulty} level quiz specifically on the topic "{topic}" with EXACTLY {question_count} DISTINCT questions.
Target Learning Goal: {learning_goal}.

{audience_rules}

CRITICAL PEDAGOGICAL & TOPIC FIDELITY RULES:
1. 100% TOPIC FOCUS: EVERY SINGLE QUESTION MUST BE DIRECTLY ABOUT "{topic}". NEVER substitute generic sustainability trivia (such as turning off water taps, turning off bedroom lights, or generic plastic bottles) unless "{topic}" is specifically about those things. Every question, option, and explanation must clearly relate to "{topic}".
2. Strictly match the target audience and difficulty level above. A "beginner" quiz MUST NEVER feel like an obscure university exam.
3. NEVER ask questions about obscure trivia (e.g., exact years a minor treaty was signed, specific paragraph numbers of legal documents, or obscure chemical isomers).
4. Generate EXACTLY {question_count} unique, non-repeating questions covering {question_count} distinct angles/facts about "{topic}". No duplicates or rephrased repeats.
5. Each question MUST have exactly 4 plausible, unambiguous options, and vary which option position (1st, 2nd, 3rd, 4th) is correct.
6. "correctAnswer" MUST be an EXACT matching string from the "options" array.
7. Include a concise, friendly, educational explanation for every question.

OUTPUT FORMAT:
Return ONLY a valid JSON object matching this schema:
{{
  "topic": "{topic}",
  "difficulty": "{difficulty}",
  "target_audience": "{audience_key}",
  "questions": [
    {{
      "id": 1,
      "question": "Question text specifically about {topic}?",
      "subtopic": "Specific subtopic within {topic}",
      "options": [
        "Option A",
        "Option B",
        "Option C",
        "Option D"
      ],
      "correctAnswer": "Option B",
      "explanation": "Short educational explanation."
    }}
  ]
}}
"""

        return request_groq_json(
            GROQ_TEXT_MODELS,
            [
                {
                    "role": "system",
                    "content": "You are an AI assistant that generates dynamic structured quiz JSON for an environmental learning app. Output strictly valid JSON.",
                },
                {"role": "user", "content": prompt},
            ],
            lambda data: self._parse_quiz(data, topic, difficulty, question_count, audience_key),
            temperature=0.7,
            timeout=20.0,
        )

    @staticmethod
    def _parse_quiz(parsed: dict, topic: str, difficulty: str, question_count: int, audience_key: str) -> QuizResponse:
        raw_questions = parsed.get("questions")
        if not isinstance(raw_questions, list):
            raise ValueError("Expected a list of questions")

        formatted_questions = []

        for item in raw_questions:
            if not isinstance(item, dict):
                continue

            q_text = item.get("question")
            raw_options = item.get("options")
            if not isinstance(q_text, str) or not q_text.strip():
                continue
            if not isinstance(raw_options, list) or len(raw_options) != 4:
                continue
            if any(not isinstance(option, str) or not option.strip() for option in raw_options):
                continue
            options = raw_options.copy()
            subtopic = item.get("subtopic") or "General Knowledge"

            # Handle possible key naming variations from LLM output
            correct = item.get("correctAnswer") or item.get("answer") or options[0]
            explanation = item.get("explanation") or "Educational summary."

            # Ensure correct answer is in options, then shuffle so answer position isn't predictable
            if correct not in options:
                options[0] = correct
            random.shuffle(options)

            formatted_questions.append(Question(
                id=len(formatted_questions) + 1,
                question=q_text.strip(),
                subtopic=subtopic,
                options=options,
                correctAnswer=correct,
                explanation=explanation
            ))

            if len(formatted_questions) == question_count:
                break

        if len(formatted_questions) < question_count:
            raise ValueError("Quiz has fewer usable questions than requested")

        return QuizResponse(
            topic=parsed.get("topic") or topic,
            difficulty=parsed.get("difficulty") or difficulty,
            target_audience=parsed.get("target_audience") or audience_key,
            questions=formatted_questions
        )

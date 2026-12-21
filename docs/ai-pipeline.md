# AI pipeline

This page covers everything between "the learner typed a topic" and "a quiz came back": topic validation, prompt design, model fallback and error handling.

## 1. Topic validation

`utils/validation.py` → `validate_environmental_topic(topic)` runs in two tiers.

### Tier 1: local heuristics (no API call)

A topic is rejected when it:

- is shorter than 2 or longer than 80 characters
- repeats a character 4+ times in a row (`aaaaa`, `11111`)
- has no letters at all
- contains *lorem ipsum* filler words
- has a word of 4+ letters with no vowel (`qwrtp`), or a 6+ letter word with 5+ consonants in a row (keyboard mashing)

Short acronyms such as *EV* pass. If the topic exactly matches one of the 11 built-in topics (Water Conservation, Climate Change, Biodiversity, Ocean Pollution and so on), it is accepted immediately.

### Tier 2: LLM classification

Anything else goes to Groq with a system prompt describing what counts as environmental: ecology, climate, sustainability, green technology (including EVs), pollution and conservation. The model must return `{"is_valid": bool, "reason": string}` at temperature 0 with an 8-second timeout. Validator models are tried fastest first: `llama-3.1-8b-instant`, then `openai/gpt-oss-120b`, `llama-3.3-70b-versatile`, `openai/gpt-oss-20b`.

### Network fallback

If Groq is temporarily unreachable, rate limited or timing out, the topic is accepted only if it contains a word from a built-in list of environmental keywords (`water`, `solar`, `plastic`, `compost`…). Otherwise the error is passed on. Missing or rejected credentials do **not** trigger this fallback.

## 2. Quiz generation

`services/ai_service.py` reads `AI_PROVIDER` on every request:

| `AI_PROVIDER` | Provider | Behaviour |
|---|---|---|
| `groq` (default) | `GroqProvider` | Live LLM generation |
| `mock` | `MockProvider` | Built-in question bank for preset topics (with a separate kids' bank), padded with generic templates. No key needed. |

`providers/gemini.py` exists as an experimental alternative but is not wired into `AIService`.

### Prompt design (`providers/groq.py`)

The prompt combines:

- **Audience rules** from `AUDIENCE_GUIDELINES`, which set vocabulary and what each difficulty means for kids (8–12), teens (13–16) and adults (16+). For example, kids' quizzes forbid chemical formulas and treaty dates.
- **Topic fidelity rules**: every question must be about the exact topic, with no generic "turn off the tap" filler.
- **Quality rules**: exactly N distinct questions, 4 plausible options each, an exact-match `correctAnswer`, and a short explanation.
- **A JSON schema** the model must follow, enforced with Groq's `response_format={"type": "json_object"}`.

Generation uses temperature 0.7 and a 20-second timeout.

### Parsing and cleanup

`GroqProvider._parse_quiz` drops any question that is not a dict, lacks text, or does not have exactly 4 non-empty string options. It accepts `answer` as an alias for `correctAnswer`, forces the correct answer into the options if the model forgot it, shuffles the options, and renumbers questions. If fewer than the requested number of usable questions remain, the response counts as invalid and the next model is tried.

## 3. Model fallback and errors

`utils/groq_client.py` → `request_groq_json()` tries each model in order, once, with SDK retries turned off.

| Situation | Action | HTTP code to the browser |
|---|---|---|
| Key missing or a placeholder | Stop before calling Groq | 503 |
| 401 / 403 from Groq | Stop | 503 |
| Timeout, 408, 504 | Stop | 504 |
| Connection error | Stop | 503 |
| 429 rate limit, 498, 5xx | Try next model | 503 if all fail |
| 404, 422, decommissioned model, bad JSON, incomplete quiz | Try next model | 502 if all fail |
| Any other 4xx | Stop | 502 |

Every message returned to the user is a fixed, friendly string. Raw provider errors are only logged.

## Changing things

- **Add or reorder models:** edit `GROQ_TEXT_MODELS` or `GROQ_VALIDATOR_MODELS` in `utils/groq_client.py`.
- **Tune the tone for an audience:** edit `AUDIENCE_GUIDELINES` in `providers/groq.py`.
- **Add a provider:** subclass `BaseAIProvider`, implement `generate_quiz` with the same signature, and add a branch in `AIService.generate_quiz`.
- After any change, run the [tests](testing.md).

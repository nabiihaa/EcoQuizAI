# API reference

Base URL in development: `http://localhost:8000`. Interactive Swagger docs are served at `/docs` and ReDoc at `/redoc`.

All bodies are JSON. Errors use FastAPI's standard shape:

```json
{ "detail": "Human-readable message" }
```

## Health

### `GET /`

```json
{ "app": "EcoQuizAI Backend API", "status": "online", "groq_key_configured": true }
```

## Authentication (`/api/auth`)

### `POST /api/auth/register`

Creates an account and logs the user in.

```json
{ "name": "Asha", "email": "asha@example.com", "password": "Green#2024" }
```

Rules: name at least 2 non-space characters; a valid email (letters, digits and `._%+-` only before the `@`); a password of 8+ characters with an uppercase letter, a lowercase letter, a digit and a special character. Emails are stored in lower case and must be unique.

**201 Created**

```json
{
  "access_token": "eyJhbGciOi...",
  "token_type": "bearer",
  "user": {
    "id": "4d6c...",
    "name": "Asha",
    "email": "asha@example.com",
    "created_at": "2026-01-15T10:30:00+00:00"
  }
}
```

**400** invalid name, email or password, or the email already exists. **422** missing fields.

### `POST /api/auth/login`

```json
{ "email": "asha@example.com", "password": "Green#2024" }
```

**200** same body as register. **401** `Invalid email or password.`

### `GET /api/auth/me` 🔒

Returns the current user's profile (`id`, `name`, `email`, `created_at`). **401** missing, invalid or expired token.

## Quiz (`/api/quiz`)

These endpoints are public.

### `POST /api/quiz/validate-topic`

```json
{ "topic": "sustainable fashion" }
```

**200**

```json
{ "is_valid": true, "reason": "Valid environmental topic." }
```

A rejected topic still returns 200, with `is_valid: false` and a reason. See [AI pipeline](ai-pipeline.md) for how decisions are made.

### `POST /api/quiz/generate`

| Field | Type | Default | Notes |
|---|---|---|---|
| `topic` | string | `"Water Conservation"` | Validated before generation |
| `difficulty` | string | `"beginner"` | `beginner`, `intermediate`, `advanced` |
| `question_count` | int | `5` | 1–20 (the UI offers 5, 10, 15, 20) |
| `target_audience` | string | `"teens"` | `kids`, `teens`, `adults` |
| `learning_goal` | string | `"Sustainability"` | Passed into the prompt |

**200**

```json
{
  "topic": "Composting",
  "difficulty": "beginner",
  "target_audience": "teens",
  "questions": [
    {
      "id": 1,
      "question": "Which of these can go into a home compost bin?",
      "subtopic": "What to Compost",
      "options": ["Vegetable peels", "Plastic wrap", "Glass jars", "Batteries"],
      "correctAnswer": "Vegetable peels",
      "explanation": "Fruit and vegetable scraps break down naturally into nutrient-rich soil."
    }
  ]
}
```

`correctAnswer` is always one of the four `options`, and option order is shuffled server-side.

## History (`/api/history`) 🔒

### `POST /api/history/save`

```json
{ "topic": "Composting", "score": 4, "total": 5, "percentage": 80 }
```

**201** `{ "status": "success", "data": { "id": "...", "completed_at": "...", ... } }`

### `GET /api/history/dashboard`

```json
{
  "quizzes_taken": 6,
  "average_score": 78,
  "topics_explored": 4,
  "strongest_topic": { "topic": "Climate Change", "score": 92 },
  "weakest_topic": { "topic": "Biodiversity", "score": 60 },
  "recent_quizzes": [ { "id": "...", "topic": "...", "score": 4, "total": 5, "percentage": 80, "completed_at": "..." } ],
  "badges": [ { "id": "eco_scholar", "title": "Eco Scholar", "icon": "🌟", "description": "Completed 5 or more quizzes", "unlocked": true } ]
}
```

`weakest_topic` is `null` until the user has quizzes on at least two topics. `recent_quizzes` holds up to 10 entries, newest first.

## Status codes

| Code | Meaning in EcoQuizAI |
|---|---|
| 400 | Invalid input, or the topic was rejected by `/generate` |
| 401 | Bad credentials, or missing/invalid/expired token |
| 404 | Token is valid but the user no longer exists |
| 422 | Request body failed Pydantic validation |
| 500 | Unexpected server error (generic message) |
| 502 | The AI returned an unusable response |
| 503 | The AI is not configured, rate limited or unavailable |
| 504 | The AI timed out |

🔒 = requires `Authorization: Bearer <token>`.

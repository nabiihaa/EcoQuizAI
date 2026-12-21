# Architecture

EcoQuizAI is a classic three-tier app: a React single-page app, a FastAPI backend, and SQLite storage, with an external LLM (Groq) for quiz content.

```mermaid
flowchart LR
    U[Learner's browser<br/>React + Vite] -- "/api/* (JSON, Bearer JWT)" --> B[FastAPI backend]
    B -- routes/auth.py --> A[(SQLite<br/>users)]
    B -- routes/history.py --> H[(SQLite<br/>quiz_history)]
    B -- routes/quiz.py --> S[AIService]
    S -- AI_PROVIDER=groq --> G[GroqProvider]
    S -- AI_PROVIDER=mock --> M[MockProvider]
    G --> C[utils/groq_client.py]
    V[utils/validation.py<br/>topic validator] --> C
    C -- HTTPS --> Q[(Groq API)]
```

## Backend layers

| Layer | Folder | Responsibility |
|---|---|---|
| Entry point | `main.py` | Creates the FastAPI app, loads `.env`, enables CORS, registers routers, exposes the `/` health check. |
| Routes | `routes/` | HTTP handling only: parse the request, call helpers, map errors to status codes. |
| Schemas | `schemas/` | Pydantic models that validate request bodies and shape responses. |
| Service | `services/ai_service.py` | Chooses the AI provider from `AI_PROVIDER`. |
| Providers | `providers/` | Build prompts and turn model output into a `QuizResponse`. All share `BaseAIProvider`. |
| Utilities | `utils/` | Groq client with model fallback and error mapping, input validation, JWT and bcrypt helpers. |
| Data | `db/` | SQLite table creation, queries, dashboard statistics and badge rules. |

## Request flow: generating a quiz

```mermaid
sequenceDiagram
    participant F as Frontend (CreateQuiz → Quiz)
    participant R as POST /api/quiz/generate
    participant V as validate_environmental_topic
    participant S as AIService
    participant G as Groq API

    F->>R: topic, difficulty, question_count, target_audience
    R->>V: validate topic
    V->>V: gibberish heuristics, preset list
    V->>G: classify topic (fast model)
    G-->>V: {"is_valid": true}
    R->>S: generate_quiz(...)
    S->>G: quiz prompt (gpt-oss-120b, then fallbacks)
    G-->>S: quiz JSON
    S-->>R: QuizResponse (answers shuffled)
    R-->>F: 200 OK + questions
    F->>F: learner answers, Results page
    F->>F: POST /api/history/save (if signed in)
```

## Authentication flow

1. `POST /api/auth/register` or `/api/auth/login` returns a JWT plus the user profile.
2. The frontend stores both in `localStorage` (`token`, `user`).
3. Protected calls (`/api/auth/me`, `/api/history/*`) send `Authorization: Bearer <token>`.
4. `get_current_user` in `routes/auth.py` decodes the token, looks up the user and injects it into the route.

Quiz generation and topic validation are public, which is what lets guests take quizzes.

## Design decisions

- **Provider abstraction.** Every AI provider implements `BaseAIProvider.generate_quiz`, so adding a new model vendor means one new class plus a branch in `AIService`.
- **Validate before generating.** Topic checks run before any expensive generation call, which saves tokens and keeps quizzes on-topic.
- **Safe error messages.** Provider errors are mapped to friendly messages and 502/503/504 codes. Raw provider details never reach the browser.
- **SQLite for simplicity.** Zero setup for a course project. Each query opens its own connection, so moving to another database only touches `db/`.

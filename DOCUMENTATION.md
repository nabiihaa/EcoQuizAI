# EcoQuizAI — Project Documentation

## Table of Contents

1. [Overview](#overview)
2. [Key Features](#key-features)
3. [System Architecture](#system-architecture)
4. [Technology Stack](#technology-stack)
5. [Project Structure](#project-structure)
6. [Setup & Local Development](#setup--local-development)
7. [Environment Variables](#environment-variables)
8. [API Reference](#api-reference)
9. [Authentication & Security](#authentication--security)
10. [AI Provider Architecture & Topic Validation](#ai-provider-architecture--topic-validation)
11. [Database Schema & Gamification](#database-schema--gamification)
12. [Frontend Pages & Routing](#frontend-pages--routing)
13. [Testing & Verification](#testing--verification)
14. [Notes & Known Limitations](#notes--known-limitations)

---

## Overview

**EcoQuizAI** is a full-stack, AI-powered environmental sustainability quiz platform. Users can generate custom multiple-choice quizzes on environmental and sustainability topics tailored to their target audience (`kids`, `teens`, `adults`) and difficulty level (`beginner`, `intermediate`, `advanced`), receive immediate educational explanations, and track their progress and achievement badges over time when signed in.

The repository consists of:
- **`backend/`** — Python **FastAPI** REST API handling authentication, topic validation, AI quiz generation, and SQLite persistence.
- **`frontend/`** — **React + Vite** single-page application communicating with the backend through `/api/*` endpoints (proxied to `http://localhost:8000` in development).

---

## Key Features

- **Dynamic Quiz Generation**: Generates unique multiple-choice questions on demand via the **Groq** API, with automatic fallback across prioritized models and answer-option shuffling.
- **Two-Tier Topic Validation**: Blocks empty input, filler text (e.g., `lorem ipsum`), and gibberish locally before verifying semantic environmental relevance with Groq AI.
- **Audience & Difficulty Calibration**: Adapts vocabulary, question focus, and complexity for `kids` (8–12), `teens` (13–16), and `adults` (16+) across `beginner`, `intermediate`, and `advanced` levels.
- **Offline Mock Mode**: Supports `AI_PROVIDER=mock` to run quiz generation without external API credentials.
- **JWT Authentication**: User registration, login, and session verification backed by `bcrypt` password hashing, strict email validation, and strong password rules.
- **Progress Dashboard & Badges**: Records completed quizzes for authenticated users, computes average scores, identifies strongest/weakest topics, lists the 10 most recent quizzes, and unlocks 7 sustainability badges.
- **Safe Provider Error Handling**: Maps upstream timeouts, rate limits, auth failures, and malformed JSON responses to appropriate HTTP status codes without leaking raw provider error details to users.

---

## System Architecture

```mermaid
flowchart LR
    Browser["React + Vite Frontend<br/>(localhost:5173)"] -->|"/api/* (Vite dev proxy)"| API["FastAPI Backend<br/>(localhost:8000)"]

    API --> AuthRouter["routes/auth.py<br/>(/api/auth)"]
    API --> QuizRouter["routes/quiz.py<br/>(/api/quiz)"]
    API --> HistoryRouter["routes/history.py<br/>(/api/history)"]

    AuthRouter --> Security["utils/security.py<br/>(bcrypt + JWT)"]
    AuthRouter --> Validation["utils/validation.py<br/>(email/password/topic)"]
    AuthRouter --> UsersDB["db/users.py"]

    QuizRouter --> Validation
    QuizRouter --> AIService["services/ai_service.py"]
    AIService --> GroqProvider["providers/groq.py"]
    AIService --> MockProvider["providers/mock_provider.py"]
    GroqProvider --> GroqClient["utils/groq_client.py"]
    Validation --> GroqClient
    GroqClient --> GroqAPI["Groq Cloud API"]

    HistoryRouter --> AuthRouter
    HistoryRouter --> HistoryDB["db/history.py"]

    UsersDB --> SQLite[("SQLite<br/>backend/db/ecoquiz.db")]
    HistoryDB --> SQLite
```

---

## Technology Stack

### Backend (`backend/requirements.txt`)
| Package | Purpose |
| --- | --- |
| `fastapi` (>=0.100.0) | Web framework and REST API routing |
| `uvicorn` (>=0.20.0) | ASGI development server |
| `pydantic` (>=2.0) | Request/response schema validation |
| `python-dotenv` (>=1.0.0) | Loading `.env` configuration |
| `groq` (>=1.7.0) | Official Groq SDK for chat completions |
| `pyjwt` (>=2.8.0) | JWT signing and verification |
| `bcrypt` (>=4.0.0) | Password hashing and verification |
| `passlib` (>=1.7.4) | Listed dependency (password helpers use `bcrypt` directly) |
| `email-validator` (>=2.0.0) | Email syntax validation |
| `google-genai` (>=0.1.0), `httpx` (>=0.24.0) | Used by `providers/gemini.py` and HTTP test client |
| `sqlite3` (stdlib) | Local relational database storage |

### Frontend (`frontend/package.json`)
| Package | Purpose |
| --- | --- |
| `react` / `react-dom` (^19.2.8) | UI library |
| `react-router-dom` (^7.18.4) | Client-side routing |
| `vite` (^8.3.0) | Dev server, proxy, and build tool |
| `tailwindcss` / `@tailwindcss/vite` (^4.3.3) | Utility CSS framework |
| `lucide-react` (^1.52.0) | Icon library |
| `eslint` (^10.10.0) | Code linting |

---

## Project Structure

```text
EcoQuizAI/
├── backend/
│   ├── db/
│   │   ├── ecoquiz.db              # Auto-created SQLite DB at runtime (gitignored)
│   │   ├── history.py              # quiz_history table, stats calculation, badges
│   │   └── users.py                # users table and lookup/create queries
│   ├── providers/
│   │   ├── base.py                 # Abstract BaseAIProvider interface
│   │   ├── gemini.py               # Gemini provider (not currently wired in AIService)
│   │   ├── groq.py                 # GroqProvider + audience prompt guidelines
│   │   └── mock_provider.py        # Offline/template-based quiz generator
│   ├── routes/
│   │   ├── auth.py                 # /api/auth/register, /login, /me
│   │   ├── history.py              # /api/history/save, /dashboard
│   │   └── quiz.py                 # /api/quiz/validate-topic, /generate
│   ├── schemas/
│   │   ├── auth.py                 # Auth Pydantic models
│   │   ├── history.py              # History, stats, and badge Pydantic models
│   │   └── quiz.py                 # Quiz and topic validation Pydantic models
│   ├── services/
│   │   └── ai_service.py           # Selects MockProvider or GroqProvider
│   ├── tests/
│   │   └── test_ai_provider_errors.py  # Unit tests for AI error/fallback behavior
│   ├── utils/
│   │   ├── groq_client.py          # Groq key loading, model lists, JSON retries/errors
│   │   ├── security.py             # bcrypt hashing and JWT creation/decoding
│   │   └── validation.py           # Email, password, and 2-tier topic validation
│   ├── .env.example                # Environment variable template
│   ├── main.py                     # FastAPI app entrypoint and CORS setup
│   └── requirements.txt            # Python dependencies
├── frontend/
│   ├── public/                     # Static assets (favicon, icons)
│   ├── src/
│   │   ├── assets/                 # Images and SVGs
│   │   ├── components/
│   │   │   ├── Sidebar.jsx         # Shared navigation sidebar & logout handler
│   │   │   └── Sidebar.css
│   │   ├── data/
│   │   │   └── mockQuizzes.js      # Local mock quiz data
│   │   ├── pages/
│   │   │   ├── Landing.jsx/.css    # Home page (/)
│   │   │   ├── Login.jsx/.css      # Sign-in page (/login)
│   │   │   ├── Signup.jsx/.css     # Registration page (/signup)
│   │   │   ├── Dashboard.jsx/.css  # Stats, badges, recent history (/dashboard)
│   │   │   ├── CreateQuiz.jsx/.css # Custom quiz builder (/create)
│   │   │   ├── Topics.jsx/.css     # Preset topic browser (/topics)
│   │   │   ├── Random.jsx/.css     # Quick random quiz (/random)
│   │   │   ├── Quiz.jsx/.css       # Interactive quiz runner (/quiz)
│   │   │   └── Results.jsx/.css    # Score review & result saving (/results)
│   │   ├── services/
│   │   │   └── api.js              # validateTopic() and fetchQuiz() helpers
│   │   ├── App.jsx                 # BrowserRouter and route definitions
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx                # React root entrypoint
│   ├── eslint.config.js
│   ├── index.html
│   ├── package.json
│   └── vite.config.js              # Proxies /api -> http://localhost:8000
├── .gitignore
├── README.md
└── DOCUMENTATION.md
```

---

## Setup & Local Development

### Prerequisites
- **Python 3.10+**
- **Node.js 18+** and **npm**
- A **Groq API key** from [console.groq.com](https://console.groq.com) (not required if running with `AI_PROVIDER=mock`)

### 1. Backend Setup
```bash
cd backend
python -m venv venv

# Activate virtual environment:
# Windows (PowerShell):
.\venv\Scripts\activate
# Windows (Git Bash):
source venv/Scripts/activate
# macOS / Linux:
source venv/bin/activate

pip install -r requirements.txt
```

Create `backend/.env` based on `backend/.env.example`, then start the server:
```bash
uvicorn main:app --reload --port 8000
```
- API root: `http://localhost:8000`
- Interactive OpenAPI docs (Swagger UI): `http://localhost:8000/docs`
- Alternative docs (ReDoc): `http://localhost:8000/redoc`

Alternatively, running `python main.py` launches Uvicorn on `0.0.0.0:${PORT}` (default `8000`) with reload enabled.

### 2. Frontend Setup
In a separate terminal:
```bash
cd frontend
npm install
npm run dev
```
- App URL: `http://localhost:5173`
- Vite automatically proxies all `/api/*` requests to `http://localhost:8000` (configured in `frontend/vite.config.js`).

Other frontend scripts:
```bash
npm run build    # Production build into frontend/dist/
npm run preview  # Preview the production build locally
npm run lint     # Run ESLint across the frontend
```

---

## Environment Variables

Configure variables in `backend/.env` (ignored by Git via `.gitignore`).

| Variable | Default | Required | Description |
| --- | --- | --- | --- |
| `GROQ_API_KEY` | `""` | Yes (when `AI_PROVIDER=groq`) | API key for Groq topic validation and quiz generation. Placeholder values (e.g., `your_groq_api_key_here`, `replace_me`, `none`, `null`) are treated as unconfigured. Reloaded dynamically on each call via `load_dotenv(..., override=True)`. |
| `PORT` | `8000` | No | Port used when running `python main.py`. |
| `AI_PROVIDER` | `groq` | No | Quiz generation backend. Set to `mock` to use `MockProvider`; any other value defaults to `GroqProvider`. |
| `JWT_SECRET` | `ecoquiz_secret_key_change_in_production_987654321` | Recommended in production | Secret key used to sign and verify JWT access tokens. Always override in production. |
| `JWT_ALGORITHM` | `HS256` | No | Signing algorithm passed to PyJWT. |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `1440` | No | JWT token lifetime in minutes (default: 24 hours). |
| `GEMINI_API_KEY` | `""` | No | Read only by the currently unwired `backend/providers/gemini.py` module. |

---

## API Reference

All routes are served from the FastAPI app in `backend/main.py`. Protected endpoints expect the header:
```http
Authorization: Bearer <access_token>
```

### Health Check

#### `GET /`
Returns API status and whether a non-placeholder `GROQ_API_KEY` is configured.

**Response (`200 OK`):**
```json
{
  "app": "EcoQuizAI Backend API",
  "status": "online",
  "groq_key_configured": true
}
```

---

### Authentication (`/api/auth`)

#### `POST /api/auth/register`
Creates a new user account and returns a JWT access token.

**Request body (`UserRegisterRequest`):**
```json
{
  "name": "Alex Green",
  "email": "alex@example.com",
  "password": "StrongPassword!1"
}
```
- `name`: minimum 2 non-whitespace characters.
- `email`: validated by strict regex and `email-validator`.
- `password`: minimum 8 characters, at least 1 uppercase letter, 1 lowercase letter, 1 digit, and 1 special character.

**Response (`201 Created`, `TokenResponse`):**
```json
{
  "access_token": "<jwt>",
  "token_type": "bearer",
  "user": {
    "id": "<uuid>",
    "name": "Alex Green",
    "email": "alex@example.com",
    "created_at": "2026-01-01T12:00:00+00:00"
  }
}
```

**Error responses:** `400 Bad Request` (invalid name/email/password or duplicate email), `422 Unprocessable Entity` (Pydantic schema failure).

---

#### `POST /api/auth/login`
Authenticates an existing user and returns a JWT access token.

**Request body (`UserLoginRequest`):**
```json
{
  "email": "alex@example.com",
  "password": "StrongPassword!1"
}
```

**Response (`200 OK`, `TokenResponse`):** Same structure as `/register`.

**Error responses:** `400 Bad Request` (missing email or password), `401 Unauthorized` (invalid email or password).

---

#### `GET /api/auth/me` *(Protected)*
Returns the profile of the currently authenticated user.

**Response (`200 OK`, `UserOut`):**
```json
{
  "id": "<uuid>",
  "name": "Alex Green",
  "email": "alex@example.com",
  "created_at": "2026-01-01T12:00:00+00:00"
}
```

**Error responses:** `401 Unauthorized` (missing/expired/invalid token), `404 Not Found` (user ID no longer exists in DB).

---

### Quiz (`/api/quiz`)

#### `POST /api/quiz/validate-topic`
Validates whether a submitted topic relates to the environment or sustainability.

**Request body (`TopicValidateRequest`):**
```json
{
  "topic": "Solar panels"
}
```

**Response (`200 OK`, `TopicValidateResponse`):**
```json
{
  "is_valid": true,
  "reason": "Valid environmental topic."
}
```

**Error responses:** `502 Bad Gateway` (invalid/incomplete AI response), `503 Service Unavailable` (missing/rejected key, rate limit, or outage when not covered by keyword fallback), `504 Gateway Timeout` (Groq timeout), `500 Internal Server Error` (unexpected error).

---

#### `POST /api/quiz/generate`
Validates the topic and generates a structured multiple-choice quiz.

**Request body (`QuizRequest`):**
```json
{
  "topic": "Water Conservation",
  "difficulty": "beginner",
  "question_count": 5,
  "learning_goal": "Sustainability",
  "target_audience": "teens"
}
```
- `topic` (default: `"Water Conservation"`)
- `difficulty` (default: `"beginner"` — `beginner`, `intermediate`, `advanced`)
- `question_count` (default: `5`, valid range: `1` to `20`)
- `learning_goal` (default: `"Sustainability"`)
- `target_audience` (default: `"teens"` — `kids`, `teens`, `adults`)

**Response (`200 OK`, `QuizResponse`):**
```json
{
  "topic": "Water Conservation",
  "difficulty": "beginner",
  "target_audience": "teens",
  "questions": [
    {
      "id": 1,
      "question": "Which action conserves water at home?",
      "subtopic": "Conservation Methods",
      "options": [
        "Fixing leaking taps",
        "Taking longer showers",
        "Watering at noon",
        "Leaving taps running"
      ],
      "correctAnswer": "Fixing leaking taps",
      "explanation": "Repairing leaks prevents significant daily water waste."
    }
  ]
}
```

**Error responses:** `400 Bad Request` (invalid/off-topic subject), `422 Unprocessable Entity` (e.g., `question_count` outside `1–20`), `502` / `503` / `504` (AI provider errors), `500` (unexpected server error).

---

### Quiz History & Dashboard (`/api/history`)

#### `POST /api/history/save` *(Protected)*
Persists a completed quiz result for the authenticated user.

**Request body (`SaveResultRequest`):**
```json
{
  "topic": "Water Conservation",
  "score": 4,
  "total": 5,
  "percentage": 80
}
```
- `topic`: non-empty string
- `score`: integer `>= 0`
- `total`: integer `>= 1`
- `percentage`: integer `0–100`

**Response (`201 Created`):**
```json
{
  "status": "success",
  "data": {
    "id": "<uuid>",
    "user_id": "<uuid>",
    "topic": "Water Conservation",
    "score": 4,
    "total": 5,
    "percentage": 80,
    "completed_at": "2026-01-01T12:05:00+00:00"
  }
}
```

---

#### `GET /api/history/dashboard` *(Protected)*
Returns summary statistics, strongest/weakest topics, the 10 most recent quizzes, and unlocked status for all 7 badges.

**Response (`200 OK`, `DashboardStatsResponse`):**
```json
{
  "quizzes_taken": 3,
  "average_score": 82,
  "topics_explored": 2,
  "strongest_topic": { "topic": "Water Conservation", "score": 90 },
  "weakest_topic": { "topic": "Climate Change", "score": 74 },
  "recent_quizzes": [
    {
      "id": "<uuid>",
      "topic": "Water Conservation",
      "score": 4,
      "total": 5,
      "percentage": 80,
      "completed_at": "2026-01-01T12:05:00+00:00"
    }
  ],
  "badges": [
    {
      "id": "water_guardian",
      "title": "Water Guardian",
      "icon": "💧",
      "description": "Scored 80%+ on Water Conservation",
      "unlocked": true
    }
  ]
}
```
*Note: When a user has no quiz history, `strongest_topic` and `weakest_topic` are `null`, `recent_quizzes` is `[]`, and all badges are still returned with `unlocked: false`. When only 1 topic has been taken, `weakest_topic` is `null`.*

---

## Authentication & Security

Implemented across `backend/routes/auth.py`, `backend/utils/security.py`, and `backend/utils/validation.py`:

- **Email Validation**:
  - Must contain `@`.
  - Checked against strict regex `^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$` (rejects invalid symbols such as `#`).
  - Further validated with `email_validator.validate_email(..., check_deliverability=False)`.
  - Stored normalized with `.strip().lower()`, and lookups compare case-insensitively (`LOWER(email) = LOWER(?)`).
- **Password Rules**:
  - Minimum length: 8 characters.
  - At least one uppercase letter (`A-Z`), one lowercase letter (`a-z`), one digit (`0-9`), and one non-alphanumeric special character.
- **Password Storage**:
  - Hashed with `bcrypt.gensalt()` and `bcrypt.hashpw()`.
  - Input bytes are truncated to 72 bytes to match bcrypt's byte limit.
- **JWT Tokens**:
  - Created via `PyJWT` with payload `{ "sub": user_id, "email": email, "exp": expiration }`.
  - Protected routes use FastAPI's `HTTPBearer` dependency (`get_current_user`).
- **Client-Side Storage**:
  - The frontend stores `token` (JWT string) and `user` (serialized `UserOut` JSON) in `localStorage`.
  - On unauthorized dashboard fetch or logout, both keys are removed.

---

## AI Provider Architecture & Topic Validation

### Provider Selection (`backend/services/ai_service.py`)
- `AI_PROVIDER=mock` → uses `MockProvider` (curated knowledge base for Water Conservation, Climate Change, and Biodiversity — including kid-friendly sets — plus generic topic templates).
- Default / any other value → uses `GroqProvider`.

### Groq Model Priority (`backend/utils/groq_client.py`)
Requests run with `max_retries=0` on the SDK client and fall through the prioritized list once per model when encountering rate limits (`429`), temporary server errors (`498`, `5xx`), missing/decommissioned models, or invalid/incomplete JSON:

- **Quiz generation (`GROQ_TEXT_MODELS`, timeout `20s`, temp `0.7`):**
  1. `openai/gpt-oss-120b`
  2. `llama-3.3-70b-versatile`
  3. `llama-3.1-8b-instant`
  4. `openai/gpt-oss-20b`
- **Topic validation (`GROQ_VALIDATOR_MODELS`, timeout `8s`, temp `0.0`):**
  1. `llama-3.1-8b-instant`
  2. `openai/gpt-oss-120b`
  3. `llama-3.3-70b-versatile`
  4. `openai/gpt-oss-20b`

Auth errors (`401`/`403`) and timeouts stop immediately on the first model and return sanitized HTTP `503`/`504` messages without logging or returning raw provider payloads.

### Quiz Parsing Safeguards (`backend/providers/groq.py`)
- Strips optional Markdown code fences around JSON output.
- Verifies every question has non-empty text, exactly 4 non-empty options, and `correctAnswer` present in `options`.
- Shuffles options randomly so the correct answer position varies.
- Rejects responses with fewer usable questions than requested so the client can try the next model.

### Two-Tier Topic Validation (`backend/utils/validation.py`)
1. **Tier 1 (Local Heuristics)**: Rejects empty input, topics shorter than 2 or longer than 80 characters, 4+ repeating characters, non-alpha text, `lorem ipsum` filler words, long consonant-only strings (length >= 4 without vowels), and keyboard-mash runs (5+ consecutive consonants in words length >= 6). Short acronyms like `EV` are allowed.
2. **Preset Shortcut**: Immediately accepts 10 built-in topics (`water conservation`, `climate change`, `biodiversity`, `renewable energy`, `waste management`, `ocean conservation`, `air pollution`, `sustainable living`, `deforestation`, `plastic pollution`).
3. **Tier 2 (Groq Semantic Classification)**: Asks Groq to return `{"is_valid": boolean, "reason": string}` for any custom topic.
4. **Network-Outage Safety Net**: Only if `AIUnavailableError` occurs (e.g., connection failure/rate limit/outage), checks words against `FALLBACK_ECO_WORDS` before raising. Invalid JSON responses still fail with HTTP `502`.

---

## Database Schema & Gamification

The SQLite database file (`backend/db/ecoquiz.db`) is automatically created and initialized when `db/users.py` and `db/history.py` are imported. It is excluded from Git via `.gitignore`.

### Table: `users`
| Column | Type | Constraints | Notes |
| --- | --- | --- | --- |
| `id` | `TEXT` | `PRIMARY KEY` | UUIDv4 string |
| `name` | `TEXT` | `NOT NULL` | Trimmed display name |
| `email` | `TEXT` | `UNIQUE NOT NULL` | Stored lowercased and trimmed |
| `hashed_password` | `TEXT` | `NOT NULL` | bcrypt hash string |
| `created_at` | `TEXT` | `NOT NULL` | UTC ISO 8601 timestamp |

### Table: `quiz_history`
| Column | Type | Constraints | Notes |
| --- | --- | --- | --- |
| `id` | `TEXT` | `PRIMARY KEY` | UUIDv4 string |
| `user_id` | `TEXT` | `NOT NULL`, `FOREIGN KEY -> users(id)` | Owning user UUID |
| `topic` | `TEXT` | `NOT NULL` | Trimmed quiz topic |
| `score` | `INTEGER` | `NOT NULL` | Correct answers |
| `total` | `INTEGER` | `NOT NULL` | Total questions |
| `percentage` | `INTEGER` | `NOT NULL` | Score percentage (`0–100`) |
| `completed_at` | `TEXT` | `NOT NULL` | UTC ISO 8601 timestamp |

### Achievement Badges (`BADGES_DEF` in `backend/db/history.py`)
| ID | Title | Icon | Unlock Condition |
| --- | --- | --- | --- |
| `water_guardian` | Water Guardian | 💧 | Score `>= 80%` on a topic containing `"water"` |
| `climate_champion` | Climate Champion | 🌡️ | Score `>= 80%` on a topic containing `"climate"` |
| `biodiversity_protector` | Biodiversity Protector | 🌿 | Score `>= 80%` on a topic containing `"biodiversity"` |
| `clean_energy_pioneer` | Clean Energy Pioneer | ⚡ | Score `>= 80%` on a topic containing `"renewable"` or `"energy"` |
| `zero_waste_hero` | Zero Waste Hero | ♻️ | Score `>= 80%` on a topic containing `"waste"` |
| `master_environmentalist` | Master Environmentalist | 🏆 | Achieve a `100%` score on any quiz |
| `eco_scholar` | Eco Scholar | 🌟 | Complete `5` or more quizzes |

---

## Frontend Pages & Routing

All routes are wrapped by the `Sidebar` layout component in `frontend/src/App.jsx`:

| Route | Component | Purpose / Backend Calls |
| --- | --- | --- |
| `/` | `Landing.jsx` | Entry landing page |
| `/login` | `Login.jsx` | Calls `POST /api/auth/login`, saves `token` and `user` to `localStorage` |
| `/signup` | `Signup.jsx` | Calls `POST /api/auth/register`, saves `token` and `user` to `localStorage` |
| `/dashboard` | `Dashboard.jsx` | Calls `GET /api/history/dashboard` with Bearer token |
| `/create` | `CreateQuiz.jsx` | Custom quiz configuration; uses `validateTopic()` and `fetchQuiz()` |
| `/topics` | `Topics.jsx` | Browse and start quizzes from preset environmental topics |
| `/random` | `Random.jsx` | Generate a randomized environmental quiz |
| `/quiz` | `Quiz.jsx` | Interactive step-by-step quiz interface |
| `/results` | `Results.jsx` | Displays score breakdown and calls `POST /api/history/save` if signed in |

Shared API helper functions live in `frontend/src/services/api.js`:
- `validateTopic(topic)` — performs client-side length and `lorem`/`ipsum` checks, then calls `POST /api/quiz/validate-topic`.
- `fetchQuiz(topic, difficulty, questionCount, learningGoal, targetAudience)` — calls `POST /api/quiz/generate` and validates that questions are returned.

---

## Testing & Verification

### Backend Unit Tests
`backend/tests/test_ai_provider_errors.py` uses Python's `unittest`, FastAPI's `TestClient`, and `httpx.MockTransport` (no live API calls required) to verify:
1. Missing `GROQ_API_KEY` returns `503` without calling Groq.
2. Rejected credentials (`401`/`403`) stop after one model and hide private provider details from responses and logs.
3. Timeouts return `504` with no SDK retries (`8s` validator, `20s` generator).
4. Connection failure retains the keyword fallback for topic validation.
5. Rate limits (`429`) and outages (`503`) return safe `503` messages after trying all models.
6. Quiz generation falls back to the next model after bad JSON or incomplete question lists.
7. Empty quiz responses return `502`.
8. `AI_PROVIDER=mock` continues working without credentials.
9. Invalid topic classifications return `502` even for keyword matches.
10. Non-boolean topic classifications trigger retry on the next validator model.
11. Unexpected exceptions return generic `500` details without leaking internals.

Run from the `backend/` folder (with the virtual environment activated):
```bash
python -m unittest discover -s tests -v
```

### Frontend Checks
Run from the `frontend/` folder:
```bash
npm run lint
npm run build
```

---

## Notes & Known Limitations

- **Unwired Gemini Provider**: `backend/providers/gemini.py` exists in the repository, but `AIService` currently supports only `GroqProvider` and `MockProvider`. `GeminiProvider.generate_quiz` also accepts `(topic, difficulty, question_count)` rather than the full 5-argument `BaseAIProvider` signature.
- **CORS Configuration**: `backend/main.py` currently sets `allow_origins=["*"]` with `allow_credentials=True` for local development convenience; restrict origins before deploying to production.
- **Default JWT Secret**: `backend/utils/security.py` includes a fallback `JWT_SECRET` string for local runs. Always set a strong, unique `JWT_SECRET` in `backend/.env` for any shared or production deployment.
- **SQLite Concurrency**: SQLite (`backend/db/ecoquiz.db`) is well-suited for local development and academic demos; migrating to PostgreSQL or another managed DB is recommended for multi-instance production deployments.

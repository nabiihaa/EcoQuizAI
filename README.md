<div align="center">

# 🌱 EcoQuizAI

**AI-generated quizzes on environmental and sustainability topics, for learners of every age.**

[![Automated tests](https://github.com/nabiihaa/EcoQuizAI/actions/workflows/tests.yml/badge.svg)](https://github.com/nabiihaa/EcoQuizAI/actions/workflows/tests.yml)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Python%203.14-009688?logo=fastapi&logoColor=white)
![Groq](https://img.shields.io/badge/AI-Groq-F55036)
![SQLite](https://img.shields.io/badge/DB-SQLite-003B57?logo=sqlite&logoColor=white)

<img src="docs/ui/landing.png" alt="EcoQuizAI landing page" width="760">

</div>

---

## What is EcoQuizAI?

EcoQuizAI turns an environmental topic into a fresh multiple-choice quiz. A learner picks a topic from the catalog, presses *Surprise Me*, or types their own topic such as *sustainable fashion* or *electric vehicles*, then chooses an age group, difficulty and length. The FastAPI backend screens the topic and asks a Groq-hosted LLM to write the questions. The results screen shows the score, every missed answer, and an explanation.

Guests can play without an account. Signed-in learners also get a dashboard with their history, strongest and weakest topics, and badges.

EcoQuizAI was built as a Software Engineering and Project Management (SEPM) course project.

## ✨ Features

| | Feature | What it does |
|---|---|---|
| 🤖 | **AI quiz generation** | Writes 5 to 20 unique questions per quiz with Groq, falling back across several models. |
| 🎯 | **Audience-aware prompts** | Separate language and difficulty rules for kids (8–12), teens (13–16) and adults (16+), at beginner, intermediate or advanced level. |
| 🛡️ | **Two-stage topic validation** | Local heuristics reject gibberish and filler text, then an LLM classifier decides whether a custom topic is genuinely environmental. |
| 📝 | **Guided quiz flow** | One question at a time, then a review with correct answers and explanations. |
| 📊 | **Learner dashboard** | Quizzes taken, average score, topics explored, strongest and weakest topic, and recent history. |
| 🏅 | **Badges** | Seven achievements, such as *Water Guardian* and *Master Environmentalist*. |
| 🔐 | **Accounts and JWT auth** | Email and password-strength checks, bcrypt-hashed passwords and bearer tokens. |
| 🧪 | **Offline mock mode** | `AI_PROVIDER=mock` serves built-in questions with no API key, for demos and tests. |

## 🛠️ Tech stack

| Layer | Technology |
|---|---|
| Frontend | React 19, Vite 8, React Router 7, Lucide React, CSS |
| Backend | FastAPI, Uvicorn, Pydantic 2 |
| AI | Groq API (`openai/gpt-oss-120b` first, then Llama 3.3 70B, Llama 3.1 8B and `gpt-oss-20b`) |
| Auth | PyJWT (HS256), bcrypt |
| Database | SQLite, created automatically |
| Testing | `unittest` + FastAPI `TestClient`, Playwright (desktop and mobile Chromium), ESLint, GitHub Actions |

## 🚀 Run locally

Use **Python 3.14** and **Node.js 24** with npm to match CI. Run these from the repository root in two terminals.

**Backend**

```bash
python -m venv .venv
source .venv/bin/activate                # Windows PowerShell: & .venv/Scripts/Activate.ps1
python -m pip install -r backend/requirements.txt
cd backend
AI_PROVIDER=mock python -m uvicorn main:app --reload --port 8000
```

In PowerShell, set mock mode with `$env:AI_PROVIDER = "mock"` before starting Uvicorn. The mock provider needs no Groq key. Use a built-in topic to try the full flow, because custom topics still use Groq for validation. The API runs at [localhost:8000](http://localhost:8000/) with interactive docs at [localhost:8000/docs](http://localhost:8000/docs).

For live AI quizzes, copy [`backend/.env.example`](backend/.env.example) to `backend/.env`, set `GROQ_API_KEY` (free at [console.groq.com](https://console.groq.com/keys)) and your own `JWT_SECRET`, then start Uvicorn without the `AI_PROVIDER=mock` prefix.

**Frontend**

```bash
cd frontend
npm ci
npm run dev
```

Open [localhost:5173](http://localhost:5173/). Vite proxies `/api` requests to FastAPI.

The [setup guide](docs/setup.md) covers every step in more detail, and [troubleshooting](docs/troubleshooting.md) lists fixes for common problems.

## ⚙️ Configuration

Settings live in `backend/.env`.

| Variable | Default | Purpose |
|---|---|---|
| `GROQ_API_KEY` | *(none)* | Groq key for quiz generation and topic validation |
| `AI_PROVIDER` | `groq` | `groq` for live AI, `mock` for offline questions |
| `JWT_SECRET` | built-in development value | Signs login tokens. **Always set your own.** |
| `JWT_ALGORITHM` | `HS256` | JWT signing algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `1440` | Token lifetime (24 hours) |
| `PORT` | `8000` | Port used by `python main.py` |
| `ECOQUIZ_DB_PATH` | `backend/db/ecoquiz.db` | SQLite file location (the test runner uses a temporary one) |
| `ECOQUIZ_API_PROXY_TARGET` | `http://localhost:8000` | Frontend only: where Vite forwards `/api` |

## 🔄 Quiz workflow

```mermaid
flowchart TD
    A[Open EcoQuizAI] --> B{Play as guest or sign in?}
    B -->|Guest| C[Choose a quiz]
    B -->|Sign up or log in| D[Open dashboard]
    D --> C
    C --> E[Pick a surprise topic, browse the catalog, or customize]
    E --> F[FastAPI validates the topic and requests questions]
    F -->|Validation or generation error| G[Show error and let the learner revise or retry]
    G --> E
    F -->|Quiz generated| H[Answer questions one at a time]
    H --> I[Review score and missed answers]
    I --> J{Signed in?}
    J -->|Yes| K[Save attempt to SQLite and update dashboard]
    J -->|Guest| L[Try another quiz or create an account]
```

## 🏗️ Architecture

React and React Router run the learner interface. FastAPI handles topic validation, quiz generation, authentication and history. The browser scores each attempt and sends signed-in results to the history API with a bearer token. SQLite stores user accounts and completed attempts, and the dashboard API calculates progress and badges from them.

```mermaid
classDiagram
    direction LR

    class AIService {
        +generate_quiz(topic, difficulty, question_count, learning_goal, target_audience) QuizResponse
    }
    class BaseAIProvider {
        <<abstract>>
        +generate_quiz(topic, difficulty, question_count, learning_goal, target_audience) QuizResponse
    }
    class GroqProvider
    class MockProvider
    class QuizResponse {
        +topic
        +difficulty
        +target_audience
        +questions
    }
    class Question {
        +id
        +question
        +subtopic
        +options
        +correctAnswer
        +explanation
    }

    BaseAIProvider <|-- GroqProvider
    BaseAIProvider <|-- MockProvider
    AIService --> GroqProvider : live
    AIService --> MockProvider : demo and tests
    BaseAIProvider ..> QuizResponse : returns
    QuizResponse "1" *-- "1..20" Question : contains
```

| API area | Endpoints | Purpose |
| --- | --- | --- |
| Authentication | `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me` | Create accounts, sign in, and retrieve the current user |
| Quiz | `POST /api/quiz/validate-topic`, `POST /api/quiz/generate` | Screen topics and return questions, answer options and explanations |
| History | `POST /api/history/save`, `GET /api/history/dashboard` | Save a signed-in attempt and read the learner's progress |

See the [architecture guide](docs/architecture.md), [API reference](docs/api.md) and [AI pipeline](docs/ai-pipeline.md) for details.

## 🖥️ User interface

Screenshots from the local app using the mock provider and a synthetic learner.

![EcoQuizAI landing page with the option to play as a guest](docs/ui/landing.png)

| Customize a quiz | Answer questions |
| --- | --- |
| ![Quiz configuration with topic, age group, difficulty, and question count](docs/ui/create-quiz.png) | ![Water Conservation question with four answer options and progress controls](docs/ui/quiz.png) |

| Review an attempt | Track progress |
| --- | --- |
| ![Result showing 4 out of 5, the missed question, its correct answer, and an explanation](docs/ui/results.png) | ![Dashboard showing one completed quiz, 80 percent average, and the Water Guardian badge](docs/ui/dashboard.png) |

[Mobile quiz screenshot](docs/ui/quiz-mobile.png)

## 🧪 Automated tests

From the repository root, with the Python environment active and dependencies installed:

```bash
(cd backend && python -m tests.run)
(cd frontend && npx playwright install chromium)
npm --prefix frontend run lint
npm --prefix frontend run test:e2e
```

On Windows, open each command's folder before running it. Playwright builds the frontend and starts its own Vite preview and FastAPI servers on ports 4173 and 8011. The backend runner uses a temporary SQLite database and needs no provider credentials. The [GitHub Actions workflow](.github/workflows/tests.yml) runs the same checks on every pull request.

| Latest local run · 21 December 2026 | Outcome |
| --- | --- |
| Backend unit and API tests | 34 passed |
| Playwright across desktop and mobile Chromium | 10 passed |
| ESLint and Vite production build | Passed |

See [TESTING.md](TESTING.md) for scenario results, defects fixed and verification limits, and the [testing guide](docs/testing.md) for writing new tests.

## 📂 Project structure

```text
EcoQuizAI/
├── backend/
│   ├── main.py              # FastAPI app, CORS, routers, health check
│   ├── routes/              # auth, quiz and history endpoints
│   ├── services/            # AIService chooses the groq or mock provider
│   ├── providers/           # Groq, Mock and experimental Gemini providers
│   ├── utils/               # Groq client, validation, JWT and bcrypt helpers
│   ├── schemas/             # Pydantic request and response models
│   ├── db/                  # SQLite tables, stats and badges
│   └── tests/               # unittest suites and the test runner
├── frontend/
│   ├── src/                 # pages, Sidebar, API client, session helper
│   ├── tests/e2e/           # Playwright scenarios
│   └── vite.config.js       # dev server and /api proxy
├── docs/                    # guides, report diagrams and UI screenshots
├── .github/workflows/       # CI
└── TESTING.md               # latest test evidence
```

## 📚 Documentation

| Guide | Covers |
|---|---|
| [Setup](docs/setup.md) | Installing and running on Windows, macOS and Linux |
| [Architecture](docs/architecture.md) | Components, request flow, auth flow and design decisions |
| [API reference](docs/api.md) | Every endpoint with request and response examples |
| [AI pipeline](docs/ai-pipeline.md) | Topic validation, prompts, model fallback and error handling |
| [Database](docs/database.md) | Tables, dashboard statistics and badge rules |
| [Frontend](docs/frontend.md) | Pages, routing, state passing and login state |
| [Testing](docs/testing.md) | Test suites, how to run them, writing new tests |
| [Troubleshooting](docs/troubleshooting.md) | Fixes for common problems |
| [Diagrams](#diagrams) | All 12 figures from the project report, below |

## 📜 License

Developed for academic and educational use as part of an SEPM course project.

---

<a id="diagrams"></a>

## 🖼️ Diagrams

These figures come from the project report. The image files are in [`docs/images/`](docs/images/).

### Figure 1. Component view

React frontend, Vite proxy, FastAPI backend layers, SQLite database and Groq Cloud API.

<p align="center"><img src="docs/images/01-component-view.png" alt="Figure 1: Component view" width="800"></p>

### Figure 2. Use-case diagram

What guests and signed-in learners can do.

<p align="center"><img src="docs/images/02-use-case.png" alt="Figure 2: Use-case diagram" width="800"></p>

### Figure 3. Activity diagram

Topic validation, quiz generation, answering and result saving.

<p align="center"><img src="docs/images/03-activity-diagram.png" alt="Figure 3: Activity diagram" width="800"></p>

### Figure 4. Sequence diagram: registration

User registration (login follows the same token-issuing path).

<p align="center"><img src="docs/images/04-sequence-registration.png" alt="Figure 4: Sequence diagram: registration" width="800"></p>

### Figure 5. Sequence diagram: quiz generation

Topic validation and AI quiz generation.

<p align="center"><img src="docs/images/05-sequence-quiz-generation.png" alt="Figure 5: Sequence diagram: quiz generation" width="800"></p>

### Figure 6. Sequence diagram: saving results

Saving a quiz result and loading dashboard statistics.

<p align="center"><img src="docs/images/06-sequence-save-result.png" alt="Figure 6: Sequence diagram: saving results" width="800"></p>

### Figure 7. Class diagram

AI service, providers, quiz schemas and error hierarchy.

<p align="center"><img src="docs/images/07-class-diagram.png" alt="Figure 7: Class diagram" width="800"></p>

### Figure 8. Entity–relationship diagram

The SQLite database.

<p align="center"><img src="docs/images/08-er-diagram.png" alt="Figure 8: Entity–relationship diagram" width="800"></p>

### Figure 9. Package diagram

Backend package organisation and dependency direction.

<p align="center"><img src="docs/images/09-package-diagram.png" alt="Figure 9: Package diagram" width="800"></p>

### Figure 10. Deployment diagram

Development deployment topology.

<p align="center"><img src="docs/images/10-deployment.png" alt="Figure 10: Deployment diagram" width="800"></p>

### Figure 11. State diagram

A quiz session in the frontend.

<p align="center"><img src="docs/images/11-quiz-state-diagram.png" alt="Figure 11: State diagram" width="800"></p>

### Figure 12. GitHub activity log

Branches, commits and the pull-request merge.

<p align="center"><img src="docs/images/12-github-activity.png" alt="Figure 12: GitHub activity log" width="800"></p>

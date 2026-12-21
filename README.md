# EcoQuizAI

EcoQuizAI is an environmental learning app that generates multiple-choice quizzes on topics such as water conservation, climate change, and biodiversity. Learners can pick a topic from the catalog, try a surprise quiz, or configure a quiz for a specific age group and difficulty. The results screen shows a score, missed answers, and explanations. Signed-in learners can revisit their history, see topic-level results, and earn badges.

## Run locally

Use Python 3.14 and Node.js 24 with npm to match CI. Run these commands from the repository root in two terminals.

**Backend**

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements.txt
cd backend
AI_PROVIDER=mock python -m uvicorn main:app --reload --port 8000
```

The mock provider serves local quiz questions without a Groq key. Use a built-in topic to try the complete flow. Custom topics outside the built-in list use Groq for semantic validation. The backend is available at [localhost:8000](http://localhost:8000/) and the interactive API reference is at [localhost:8000/docs](http://localhost:8000/docs).

To enable live generation, copy [`backend/.env.example`](backend/.env.example) to `backend/.env`, set `GROQ_API_KEY` and your own `JWT_SECRET`, and start Uvicorn without the `AI_PROVIDER=mock` prefix. The default live provider is Groq, with `openai/gpt-oss-120b` first in the generation model list. In Windows PowerShell, activate the environment with `& .venv/Scripts/Activate.ps1` and set mock mode with `$env:AI_PROVIDER = "mock"` before starting Uvicorn.

**Frontend**

```bash
cd frontend
npm ci
npm run dev
```

Open the app at [localhost:5173](http://localhost:5173/). The Vite development server proxies `/api` requests to FastAPI.

## Quiz workflow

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

## Architecture and UML

React and React Router run the learner interface. FastAPI handles topic validation, quiz generation, authentication, and history. The browser scores each attempt and sends signed-in results to the history API with a bearer token. SQLite stores user accounts and completed attempts. The dashboard API calculates progress and badges from those attempts.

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
| Quiz | `POST /api/quiz/validate-topic`, `POST /api/quiz/generate` | Screen topics and return questions, answer options, and explanations |
| History | `POST /api/history/save`, `GET /api/history/dashboard` | Save a signed-in attempt and read the learner's progress |

## User interface

Screenshots from the local app using the mock provider and a synthetic learner.

![EcoQuizAI landing page with the option to play as a guest](docs/ui/landing.png)

| Customize a quiz | Answer questions |
| --- | --- |
| ![Quiz configuration with topic, age group, difficulty, and question count](docs/ui/create-quiz.png) | ![Water Conservation question with four answer options and progress controls](docs/ui/quiz.png) |

| Review an attempt | Track progress |
| --- | --- |
| ![Result showing 4 out of 5, the missed question, its correct answer, and an explanation](docs/ui/results.png) | ![Dashboard showing one completed quiz, 80 percent average, and the Water Guardian badge](docs/ui/dashboard.png) |

[Mobile quiz screenshot](docs/ui/quiz-mobile.png)

## Automated tests

From the repository root with the Python environment active and dependencies installed:

```bash
(cd backend && python -m tests.run)
(cd frontend && npx playwright install chromium)
npm --prefix frontend run lint
npm --prefix frontend run test:e2e
```

On Windows, open each command's folder before running it. Playwright builds the frontend and starts its own Vite preview and FastAPI servers on ports 4173 and 8011. The test runner uses a temporary SQLite database and runs without provider credentials. The GitHub Actions workflow runs the same checks and uploads the results. [Workflow definition](.github/workflows/tests.yml)

| Latest local run · 21 December 2026 | Outcome |
| --- | --- |
| Backend unit and API tests | 34 passed |
| Playwright across desktop and mobile Chromium | 10 passed |
| ESLint and Vite production build | Passed |

See [TESTING.md](TESTING.md) for the scenario results, defects fixed, and verification limits.

## Project layout

- [`frontend/src/`](frontend/src/) contains the React UI, routing, and API client.
- [`backend/`](backend/) contains the FastAPI routes, Pydantic schemas, providers, and SQLite access.
- [`backend/tests/`](backend/tests/) and [`frontend/tests/e2e/`](frontend/tests/e2e/) contain the automated suites.
- [`docs/ui/`](docs/ui/) contains the screenshots used here.

EcoQuizAI was developed for academic and educational use.

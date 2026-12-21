# Testing guide

This page explains how the test suites are organised and how to add to them. For the latest results, defects found and verification limits, see [TESTING.md](../TESTING.md).

## Running everything

From the repository root, with the Python environment active:

```bash
(cd backend && python -m tests.run)
(cd frontend && npx playwright install chromium)   # first time only
npm --prefix frontend run lint
npm --prefix frontend run test:e2e
```

The [GitHub Actions workflow](../.github/workflows/tests.yml) runs the same four steps on every pull request, on pushes to `main`, and on manual dispatch. It uploads the backend log, the Playwright HTML report and JUnit XML as the `test-results` artifact.

## Backend (`backend/tests/`)

`tests/run.py` is the entry point. Before importing the app, it:

- points `ECOQUIZ_DB_PATH` at a temporary SQLite file
- sets `AI_PROVIDER=mock`, an empty `GROQ_API_KEY` and a test-only `JWT_SECRET`
- disables `.env` loading, so your local keys are never used

| Suite | Covers |
|---|---|
| `test_validation.py` | Email and password rules, bcrypt and JWT helpers (including expired and tampered tokens), topic heuristics, preset topics, Groq classification and the keyword fallback |
| `test_api.py` | Health check, register/login/`me`, invalid signup, topic validation, mock quiz generation, invalid topics, history save and dashboard stats |
| `test_ai_provider_errors.py` | Missing or rejected keys, timeouts, rate limits, outages, bad JSON, incomplete quizzes and model fallback, using simulated Groq HTTP responses |

Run a single test:

```bash
cd backend
python -m tests.run   # whole suite
python -m unittest tests.test_api.TestEcoQuizAPI.test_health_root   # one test; set the env vars above first
```

### Writing a backend test

- Put it in the matching `test_*.py` file, or a new one in `backend/tests/`. `tests.run` discovers it automatically.
- Call endpoints through `TestClient(app)`.
- Never call the real Groq API. Patch `get_groq_api_key` and the Groq client the way the existing tests do.
- Assert on status codes and the user-facing `detail`, and check that raw provider errors never leak.

## Browser (`frontend/tests/e2e/`)

Playwright runs each scenario in **Desktop Chrome** and **Pixel 7** emulation. `playwright.config.js` builds the app, starts the real backend with `python -m tests.run --serve 8011`, and starts `vite preview` on port 4173 with `ECOQUIZ_API_PROXY_TARGET` pointing at that backend.

| Scenario | What it proves |
|---|---|
| Sign-up, quiz, review, history | Validation errors, scoring, badge unlock, saved history, logout and login |
| Guest surprise quiz | Guests can finish a quiz and nothing is saved |
| Topic catalog | Filters, empty state, search, starting a quiz |
| Custom quiz | Gibberish is rejected and the chosen settings reach the quiz |
| Generation error | A simulated 503 is shown and a retry succeeds |

Useful options:

- `npx playwright show-report` from `frontend/` opens the HTML report.
- `ECOQUIZ_CAPTURE_UI=1 npm run test:e2e` saves the screenshots used in the README into `test-results/`.
- Ports 4173 and 8011 must be free.

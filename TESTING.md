# EcoQuizAI — Testing & Validation

This document describes the automated test suite, validation checks, and verification results for EcoQuizAI.

---

## 1. Automated Backend Tests (`backend/tests/`)

The backend test suite uses Python's standard-library `unittest` framework with FastAPI's `TestClient` (`httpx`), an isolated temporary SQLite database per test case (so `backend/db/ecoquiz.db` is never modified), and `AI_PROVIDER=mock` / mocked Groq SDK calls for deterministic offline execution.

### How to Run

From the repository root:

```powershell
& "backend\venv\Scripts\python.exe" -m unittest discover -s backend/tests -v
```

### Test Suites

#### A. Unit & Security Validation ([`backend/tests/test_validation.py`](backend/tests/test_validation.py))

| Test Class / Case | Scope Verified | Result |
|---|---|---|
| `TestEmailValidation` (`test_valid_emails_pass`, `test_invalid_emails_raise`) | Accepts valid emails; rejects missing `@`, illegal chars (`xy#@gmail.com`, `xyz@#.com`), invalid domains | Pass |
| `TestPasswordValidation` (`test_strong_password_passes`, `test_weak_passwords_raise`) | Enforces 8+ chars, uppercase, lowercase, digit, and special character | Pass |
| `TestSecurityHelpers` | `bcrypt` hashing/verification, JWT encoding/decoding, expired and tampered JWT rejection | Pass |
| `TestTopicValidation` | Anti-gibberish heuristics (short, >80 chars, repeated chars, digits-only, `lorem ipsum`, consonant/keyboard mashes), preset topic acceptance, missing/invalid Groq key (`AIConfigurationError`), mocked Groq valid/off-topic responses, transient outage `FALLBACK_ECO_WORDS` | Pass |

#### B. API Integration Tests ([`backend/tests/test_api.py`](backend/tests/test_api.py))

| Test Case | Endpoint(s) & Behavior Verified | Result |
|---|---|---|
| `test_health_root` | `GET /` returns `status: "online"` and `groq_key_configured` | Pass |
| `test_register_login_and_me_flow` | `POST /api/auth/register` (201 + JWT), duplicate email rejection (400), `POST /api/auth/login` (200 / 401), `GET /api/auth/me` (200 with Bearer token, 401/403 without) | Pass |
| `test_register_rejects_invalid_email_and_weak_password` | Rejects malformed email and weak password with HTTP 400 | Pass |
| `test_validate_topic_endpoint` | `POST /api/quiz/validate-topic` accepts preset topics, rejects gibberish and mocked off-topic requests | Pass |
| `test_generate_quiz_with_mock_provider` | `POST /api/quiz/generate` returns requested question count, 4 options per question, `correctAnswer` present in `options`, and `explanation` | Pass |
| `test_generate_quiz_rejects_invalid_topic` | Rejects `lorem ipsum` with HTTP 400 | Pass |
| `test_history_save_and_dashboard_stats` | `GET /api/history/dashboard` blank state, `POST /api/history/save` (201), dashboard aggregation (`quizzes_taken`, `average_score`, `topics_explored`, `strongest_topic`, `weakest_topic`, unlocked badges) | Pass |

**Latest Run Summary:** `Ran 23 tests in 3.941s — OK`

---

## 2. Frontend Build & Lint Validation

| Check | Command | Outcome | Notes |
|---|---|---|---|
| Production Build | `npm --prefix frontend run build` | **Pass** (`✓ built in 11.79s`) | Bundled 1,925 modules into `frontend/dist/` |
| ESLint | `npm --prefix frontend run lint` | **6 pre-existing errors** | `react-hooks/set-state-in-effect` in `Sidebar.jsx`, `Dashboard.jsx`, `Results.jsx`; `no-unused-vars` in `Dashboard.jsx`, `Login.jsx`, `Signup.jsx` |

---

## 3. Manual End-to-End Validation Checklist

1. **Authentication:** Sign up with a valid email & strong password → verify redirect to dashboard; test invalid email/password error messages on Signup/Login.
2. **Topic Screening:** On Create Quiz, enter gibberish (`asdfghjkl`), filler (`lorem ipsum`), and off-topic text → confirm validation blocks quiz generation; enter a valid eco topic (e.g., `Water Conservation`, `Solar Energy`) → confirm quiz starts.
3. **Quiz Flow & Review:** Answer all questions step-by-step → verify score, percentage, correct answers, and explanations on the Results page.
4. **Dashboard Persistence:** Return to Dashboard → confirm `quizzes_taken`, `average_score`, `topics_explored`, strongest/weakest topics, recent quizzes, and badges update accurately.

---

## 4. Environment Notes

- `backend/requirements.txt` does not currently list the `groq` package, and `groq` is not installed in `backend/venv`. When running live Groq mode (`AI_PROVIDER=groq`), install `groq` (`pip install groq`) and set a valid `GROQ_API_KEY` in `backend/.env`.

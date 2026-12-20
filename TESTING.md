# EcoQuizAI — Testing & Validation

This document describes the automated test suite, validation checks, and verification results for EcoQuizAI.

---

## 1. Automated Backend Tests (`backend/tests/`)

The backend test suite uses Python's standard-library `unittest` framework with FastAPI's `TestClient` (`httpx`), `httpx.MockTransport` for deterministic Groq error/response testing, an isolated temporary SQLite database for API history/auth tests (so `backend/db/ecoquiz.db` is never modified), and `AI_PROVIDER=mock` where appropriate.

### How to Run

From the `backend/` folder:

```powershell
cd backend
python -m unittest discover -s tests -v
```

*(If running from `backend\venv`, ensure `pip install -r requirements.txt` has been run so `groq` is installed in the virtual environment.)*

### Test Suites

#### A. Unit & Security Validation ([`backend/tests/test_validation.py`](backend/tests/test_validation.py)) — 16 tests

| Test Class / Case | Scope Verified | Result |
|---|---|---|
| `TestEmailValidation` (`test_valid_emails_pass`, `test_invalid_emails_raise`) | Accepts valid emails; rejects missing `@`, illegal chars (`xy#@gmail.com`, `xyz@#.com`), invalid domains | Pass |
| `TestPasswordValidation` (`test_strong_password_passes`, `test_weak_passwords_raise`) | Enforces 8+ chars, uppercase, lowercase, digit, and special character | Pass |
| `TestSecurityHelpers` | `bcrypt` hashing/verification, JWT encoding/decoding, expired and tampered JWT rejection | Pass |
| `TestTopicValidation` | Anti-gibberish heuristics (short, >80 chars, repeated chars, digits-only, `lorem ipsum`, consonant/keyboard mashes), preset topic acceptance, missing/401 Groq key (`AIConfigurationError`), mocked Groq valid/off-topic responses, transient `AIUnavailableError` fallback to `FALLBACK_ECO_WORDS` | Pass |

#### B. API Integration Tests ([`backend/tests/test_api.py`](backend/tests/test_api.py)) — 7 tests

| Test Case | Endpoint(s) & Behavior Verified | Result |
|---|---|---|
| `test_health_root` | `GET /` returns `status: "online"` and `groq_key_configured` | Pass |
| `test_register_login_and_me_flow` | `POST /api/auth/register` (201 + JWT), duplicate email rejection (400), `POST /api/auth/login` (200 / 401), `GET /api/auth/me` (200 with Bearer token, 401/403 without) | Pass |
| `test_register_rejects_invalid_email_and_weak_password` | Rejects whitespace-only names, malformed emails, and weak passwords with HTTP 400 | Pass |
| `test_validate_topic_endpoint` | `POST /api/quiz/validate-topic` accepts preset topics, rejects gibberish and mocked off-topic requests | Pass |
| `test_generate_quiz_with_mock_provider` | `POST /api/quiz/generate` returns requested question count, 4 options per question, `correctAnswer` present in `options`, and `explanation` | Pass |
| `test_generate_quiz_rejects_invalid_topic` | Rejects `lorem ipsum` with HTTP 400 and out-of-range `question_count` with HTTP 422 | Pass |
| `test_history_save_and_dashboard_stats` | `GET /api/history/dashboard` blank state, rejects invalid score/percentage bounds (422), `POST /api/history/save` (201), dashboard aggregation (`quizzes_taken`, `average_score`, `topics_explored`, `strongest_topic`, `weakest_topic`, case-insensitive unlocked badges) | Pass |

#### C. AI Provider Error Handling ([`backend/tests/test_ai_provider_errors.py`](backend/tests/test_ai_provider_errors.py)) — 11 tests

Covers missing/rejected Groq credentials (`503`), timeouts (`504` without SDK retries), connection errors keeping keyword fallback (`200`), rate limits/outages (`503`), model fallback on malformed JSON or incomplete quizzes, empty responses (`502`), explicit `AI_PROVIDER=mock` operation, and unexpected `500` sanitization.

**Latest Run Summary:** `Ran 34 tests in 4.388s — OK`

---

## 2. Frontend Build & Lint Validation

| Check | Command | Outcome | Notes |
|---|---|---|---|
| Production Build | `npm --prefix frontend run build` | **Pass** (`✓ built in 1.83s`) | Bundled 1,925 modules into `frontend/dist/` |
| ESLint | `npm --prefix frontend run lint` | **2 pre-existing errors** | `react-hooks/set-state-in-effect` in `Sidebar.jsx` and `Dashboard.jsx` |

---

## 3. Manual End-to-End Validation Checklist

1. **Authentication:** Sign up with a valid email & strong password → verify redirect to dashboard; test invalid email/password error messages on Signup/Login.
2. **Topic Screening:** On Create Quiz, enter gibberish (`asdfghjkl`), filler (`lorem ipsum`), and off-topic text → confirm validation blocks quiz generation; enter a valid eco topic (e.g., `Water Conservation`, `Solar Energy`) → confirm quiz starts.
3. **Quiz Flow & Review:** Answer all questions step-by-step → verify score, percentage, correct answers, and explanations on the Results page.
4. **Dashboard Persistence:** Return to Dashboard → confirm `quizzes_taken`, `average_score`, `topics_explored`, strongest/weakest topics, recent quizzes, and badges update accurately.

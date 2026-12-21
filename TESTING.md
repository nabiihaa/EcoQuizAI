# Testing and validation

## Results for 21 December 2026

The local run used macOS 27.3 on arm64, Python 3.14.7, Node.js 26.13.1, Vite 8.3.0, and Playwright 1.66.1. The browser suite ran against the built React app, a local FastAPI server, an isolated SQLite database, and the mock generation provider.

| Check | Command | Result |
| --- | --- | --- |
| Backend unit and API tests | `python -m tests.run` from `backend/` | **34 passed** in 1.47 seconds |
| Production build | `npm run build` from `frontend/` | **Passed**, 1,926 modules transformed |
| Desktop and mobile browser tests | `npm run test:e2e -- --workers=1` from `frontend/` | **10 passed** in 22.7 seconds, five per profile |
| Frontend lint | `npm run lint` from `frontend/` | **Passed** |

### Backend outcomes

| Suite | Passed | What it verifies |
| --- | ---: | --- |
| [Validation](backend/tests/test_validation.py) | 16 | Email and password rules, password hashing and JWT helper behavior, and topic screening |
| [API integration](backend/tests/test_api.py) | 7 | Health, signup and login, authenticated profile and history, quiz payloads, dashboard statistics, and badges |
| [Provider responses](backend/tests/test_ai_provider_errors.py) | 11 | Groq configuration errors, timeouts, rate limits, outages, malformed and incomplete responses, and model fallback through simulated HTTP responses |

### Browser outcomes

Each [Playwright scenario](frontend/tests/e2e/quiz.spec.js) passed in Desktop Chrome and Pixel 7 emulation using Chromium.

The first GitHub Actions run exposed a duplicate test account when the browser projects shared a worker. The signup fixture now uses a separate email for each browser project. The local run above uses one worker to check that setup.

| Scenario | Verified outcome |
| --- | --- |
| Signed-in quiz and history | Signup rejected mismatched passwords. A completed quiz showed **4/5 (80%)** with the missed answer and explanation, unlocked Water Guardian, and saved one history entry. Logout returned to the landing page. An unauthenticated dashboard request redirected to login. Login rejected a wrong password and restored the saved history after valid sign-in. |
| Guest surprise quiz | Ocean Pollution loaded and could be completed for **5/5**. The results offered account creation, and the browser sent no history save request. |
| Topic catalog | Combined filters showed the empty state. Clearing them and searching for pollinators found Biodiversity and started its intermediate quiz. |
| Custom quiz | The API and UI rejected keyboard mashing. A typed built-in topic generated a 10-question quiz with the selected kids audience and intermediate difficulty. |
| Generation error and retry | A simulated HTTP 503 showed the provider error and a path back to quiz setup. Generating again loaded a quiz. |

### Defects found and fixed

- **Built-in Ocean Pollution topic required Groq validation.** It returned HTTP 503 in an offline browser run. The backend now recognizes the topic as a built-in choice in the catalog and surprise quiz flows.
- **The mobile sidebar hid button names and the logo extended beyond the sidebar.** The buttons now have explicit accessible names, and the logo fits the collapsed width.
- **Logout could land on the login page.** The sidebar now reads the session when the route renders. Removing effect-driven session state from the sidebar and dashboard also resolved the two existing React lint errors.
- **The dashboard said no quizzes had been completed when the learner had attempted only one topic.** It now explains that a second topic is needed to calculate the weakest topic.

### Verification limits

- Live Groq responses, production deployment, physical phones, and browser engines other than Chromium were outside this run.
- The npm audit summary reported 10 dependency advisories, including 4 in the `--omit=dev` scan. Dependency remediation is pending.

## Reproduce the results

Install the prerequisites in the [README](README.md#run-locally). Activate the Python environment in the terminal that starts Playwright so its backend subprocess uses the installed dependencies.

```bash
(cd backend && python -m tests.run)
(cd frontend && npx playwright install chromium)
npm --prefix frontend run lint
npm --prefix frontend run test:e2e
```

The backend runner creates a temporary database before importing the app and disables project `.env` loading. Playwright builds the app and launches both servers on localhost. Ports 4173 and 8011 must be available.

- Open the HTML report with `npx playwright show-report` from `frontend/`. JUnit results are written to `frontend/test-results/junit.xml`, alongside traces and screenshots for failures.
- To capture the documented screens again on macOS or Linux, run `ECOQUIZ_CAPTURE_UI=1 npm run test:e2e` from `frontend/` and look in `test-results/`.
- The [Automated tests workflow](.github/workflows/tests.yml) runs on pull requests, pushes to `main`, and manual dispatch. Its `test-results` artifact contains the backend log, browser report, and JUnit XML.

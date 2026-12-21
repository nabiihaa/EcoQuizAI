# Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| "Cannot connect to the backend server…" in the UI | Backend not running, or not on port 8000 | Start it with `uvicorn main:app --reload --port 8000` from `backend/`. |
| "The AI service is not configured…" (503) | `GROQ_API_KEY` missing or still the placeholder | Put a real key in `backend/.env` (not the repo root). The key is re-read on each request, so no restart is needed. Check `GET /` shows `groq_key_configured: true`. |
| "The AI service could not authenticate…" (503) | Key revoked or mistyped | Create a new key at [console.groq.com/keys](https://console.groq.com/keys). |
| "The AI service is rate limited…" (503) | Groq free-tier limits | Wait a minute, use fewer questions, or switch to `AI_PROVIDER=mock` for demos. |
| "The AI service timed out…" (504) | Slow network or large quiz | Retry, or request fewer questions. |
| "…incomplete or invalid response" (502) | Every model returned unusable JSON | Retry. If it keeps happening, a model may be decommissioned: update `GROQ_TEXT_MODELS`. |
| Custom topics fail in mock mode | Topic validation still uses Groq | Use a preset topic, or add a key. |
| `ModuleNotFoundError` when starting the backend | Virtual env not active, or run from the wrong folder | Activate `.venv` and run from inside `backend/`. |
| `uvicorn: command not found` | Dependencies not installed in this env | `python -m pip install -r backend/requirements.txt`, then `python -m uvicorn main:app --reload`. |
| Port 8000 or 5173 already in use | Another process holds the port | Stop it, or use another port and set `ECOQUIZ_API_PROXY_TARGET` for the frontend. |
| Playwright fails to start its servers | Port 4173 or 8011 in use, or the Python env isn't active in that terminal | Free the ports and activate `.venv` before `npm run test:e2e`. |
| `Executable doesn't exist` from Playwright | Browser not installed | `npx playwright install chromium` in `frontend/`. |
| Logged out unexpectedly | Token expired (24 h by default) or `JWT_SECRET` changed | Log in again. Changing the secret invalidates all tokens. |
| Want to wipe all users and history | — | Stop the backend and delete `backend/db/ecoquiz.db`. |
| PowerShell blocks `Activate.ps1` | Execution policy | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, or use `.venv\Scripts\activate.bat` in cmd. |

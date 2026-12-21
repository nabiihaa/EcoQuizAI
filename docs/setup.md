# Setup guide

## Prerequisites

| Tool | Version | Check with |
|---|---|---|
| Python | 3.14 (matches CI) | `python --version` |
| Node.js | 24 (matches CI) | `node --version` |
| npm | comes with Node | `npm --version` |
| Groq API key | free | [console.groq.com/keys](https://console.groq.com/keys) |

The Groq key is optional if you only want to try the app in mock mode.

## 1. Get the code

```bash
git clone https://github.com/nabiihaa/EcoQuizAI.git
cd EcoQuizAI
```

## 2. Backend

Create the virtual environment in the repository root:

```bash
python -m venv .venv
```

Activate it:

| OS | Command |
|---|---|
| macOS / Linux | `source .venv/bin/activate` |
| Windows (PowerShell) | `& .venv/Scripts/Activate.ps1` |
| Windows (cmd) | `.venv\Scripts\activate.bat` |

Install the dependencies and create your environment file:

```bash
python -m pip install -r backend/requirements.txt
cd backend
cp .env.example .env      # Windows: copy .env.example .env
```

Edit `backend/.env`:

```env
GROQ_API_KEY=gsk_...                 # your real key
AI_PROVIDER=groq                     # or "mock" to run without a key
JWT_SECRET=<a long random string>
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
PORT=8000
```

Generate a secret with:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Start the server:

```bash
python -m uvicorn main:app --reload --port 8000
```

To try the app without a Groq key, start it in mock mode instead: `AI_PROVIDER=mock python -m uvicorn main:app --reload --port 8000` (PowerShell: `$env:AI_PROVIDER = "mock"` first).

Check it by opening <http://localhost:8000>. You should see:

```json
{ "app": "EcoQuizAI Backend API", "status": "online", "groq_key_configured": true }
```

If `groq_key_configured` is `false`, the key is missing or still the placeholder. The Swagger UI at <http://localhost:8000/docs> lets you try every endpoint.

The SQLite database file `backend/db/ecoquiz.db` is created automatically the first time the backend starts. Set `ECOQUIZ_DB_PATH` to store it somewhere else.

## 3. Frontend

In a new terminal:

```bash
cd frontend
npm ci
npm run dev
```

Open <http://localhost:5173>. If the backend runs somewhere other than `http://localhost:8000`, set `ECOQUIZ_API_PROXY_TARGET` before `npm run dev`.

## 4. Try it

1. Click **Sign up** and create an account. Passwords need 8+ characters with an uppercase letter, a lowercase letter, a digit and a special character.
2. Open **Create Quiz**, enter a topic such as *Composting*, choose an audience and difficulty, and generate.
3. Finish the quiz. Your result is saved and appears on the **Dashboard**.

## Run the tests

See the [testing guide](testing.md).

## Production build

```bash
cd frontend
npm run build      # output in frontend/dist
```

The Vite proxy only exists in development. In production, serve `dist/` from the same origin as the API (for example behind a reverse proxy that sends `/api` to Uvicorn), or update the fetch URLs. Before deploying, also set a strong `JWT_SECRET` and restrict `allow_origins` in `backend/main.py`.

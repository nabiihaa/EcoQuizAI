# Frontend guide

The frontend is a React 19 single-page app built with Vite and React Router 7. Every page is rendered inside the `Sidebar` layout component.

## Routes

| Path | Page | Who can use it | Purpose |
|---|---|---|---|
| `/` | `Landing` | Everyone | Introduction, sign in, sign up or continue as a guest |
| `/signup` | `Signup` | Everyone | Create an account |
| `/login` | `Login` | Everyone | Sign in |
| `/dashboard` | `Dashboard` | Signed-in | Stats, recent quizzes, badges |
| `/topics` | `Topics` | Everyone | Catalogue of preset topics with descriptions and tags |
| `/create` | `CreateQuiz` | Everyone | Custom topic, audience, difficulty and question count |
| `/random` | `Random` | Everyone | "Surprise Me": random preset topic, teens, beginner |
| `/quiz` | `Quiz` | Everyone | Fetches and runs the quiz |
| `/results` | `Results` | Everyone | Score, answer review and explanations |

## User flow

```mermaid
flowchart LR
    L[Landing] --> S[Signup / Login] --> D[Dashboard]
    L --> R[Random]
    D --> T[Topics] & C[CreateQuiz] & R
    T & C & R -- "navigate('/quiz', {state})" --> Q[Quiz]
    Q -- "navigate('/results', {state})" --> RS[Results]
    RS -- signed in: auto-save --> D
```

## Passing quiz settings between pages

Pages do not share a global store. The quiz settings travel in React Router's navigation state:

```js
navigate("/quiz", {
  state: { topic, targetAudience, difficulty, questionCount },
});
```

`Quiz` reads `location.state`, calls `fetchQuiz()` and, when the learner finishes, passes the score and answers to `/results` the same way. Refreshing `/quiz` or `/results` loses that state. `Quiz` then falls back to its defaults (Water Conservation), and `Results` shows placeholder values and skips the auto-save, because it only saves when navigation state is present.

## API calls

| Function / page | Endpoint |
|---|---|
| `services/api.js` → `validateTopic()` | `POST /api/quiz/validate-topic` |
| `services/api.js` → `fetchQuiz()` | `POST /api/quiz/generate` |
| `Signup.jsx` | `POST /api/auth/register` |
| `Login.jsx` | `POST /api/auth/login` |
| `Dashboard.jsx` | `GET /api/history/dashboard` |
| `Results.jsx` | `POST /api/history/save` |

All URLs are relative (`/api/...`). The proxy in `vite.config.js` sends them to `http://localhost:8000`, or to `ECOQUIZ_API_PROXY_TARGET` if set. The Playwright tests use that variable to point at their own backend on port 8011.

## Login state

After sign-up or login, the app stores:

- `localStorage.token`: the JWT
- `localStorage.user`: the user object as JSON

Pages check `Boolean(localStorage.getItem("token"))` to show signed-in UI, and `services/session.js` → `readStoredUser()` safely parses the stored user. The Sidebar reads the session on every route change, so logging out updates it straight away. `Dashboard` redirects to `/login` if there is no token, or if the API answers 401 (and then clears both keys). `Results` saves the result only when a token exists, so guest results are never stored.

## Styling

Each page has its own CSS file next to it (`Quiz.jsx` + `Quiz.css`). Global resets are in `index.css` and `App.css`. Icons come from `lucide-react`. Tailwind CSS 4 is installed but the existing pages use plain CSS.

## Tests

Browser tests live in `tests/e2e/` and run with `npm run test:e2e`. See the [testing guide](testing.md).

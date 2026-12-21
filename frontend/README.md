# EcoQuizAI frontend

The React single-page app for EcoQuizAI, built with Vite.

## Scripts

| Command | What it does |
|---|---|
| `npm ci` | Install the exact locked dependencies |
| `npm run dev` | Start the dev server at <http://localhost:5173> |
| `npm run build` | Build for production into `dist/` |
| `npm run preview` | Serve the production build locally |
| `npm run lint` | Run ESLint |
| `npm run test:e2e` | Build, then run the Playwright tests in desktop and mobile Chromium |

The backend must be running on port 8000. During development, `vite.config.js` proxies every `/api/*` request to `http://localhost:8000`, so the frontend always calls relative URLs such as `/api/quiz/generate`. Set `ECOQUIZ_API_PROXY_TARGET` to send them to a different backend.

## Layout

```text
src/
├── App.jsx              # Routes, all wrapped in <Sidebar>
├── main.jsx             # React entry point
├── components/
│   └── Sidebar.jsx      # Navigation: Dashboard, Explore Topics, Create Quiz, Surprise Me
├── pages/
│   ├── Landing.jsx      # Home page, entry for guests and sign-in
│   ├── Login.jsx        # POST /api/auth/login
│   ├── Signup.jsx       # POST /api/auth/register
│   ├── Dashboard.jsx    # GET /api/history/dashboard (signed in only)
│   ├── Topics.jsx       # Catalogue of preset topics
│   ├── CreateQuiz.jsx   # Custom topic, audience, difficulty and length
│   ├── Random.jsx       # "Surprise Me" random topic
│   ├── Quiz.jsx         # Generates and runs the quiz
│   └── Results.jsx      # Score, review, auto-save for signed-in users
├── services/
│   ├── api.js           # validateTopic() and fetchQuiz()
│   └── session.js       # readStoredUser() for the signed-in user
└── data/
    └── mockQuizzes.js   # Template questions (not used by the main flow)
```

Browser tests live in `tests/e2e/` and are configured in `playwright.config.js`.

See [docs/frontend.md](../docs/frontend.md) for the page flow, how quiz settings pass between pages, and how login state is stored.

# 🌱 EcoQuizAI — Environmental Sustainability Quiz Generator

EcoQuizAI is an AI-powered interactive assessment and learning platform designed to promote environmental literacy and sustainability awareness. Leveraging the high-speed **Groq API** (`openai/gpt-oss-120b`), the platform dynamically generates real-time, non-repetitive multiple-choice quizzes across various sustainability domains with intelligent topic validation, secure JWT authentication, and personalized progress tracking.

---

## ✨ Features

- **Dynamic GenAI Question Synthesis**: Eliminates static question sets by generating contextually relevant questions on demand via Groq.
- **Smart Topic Screening & Validation**: Filters out gibberish, nonsense words, and off-topic requests to ensure every quiz remains strictly focused on environmental topics and sustainability.
- **Locked Sustainability Focus**: Aligns all quizzes to environmental core goals.
- **Interactive Quiz Interface**: Step-by-step answering enforcement with immediate review, displaying correct answers and rationale for missed questions.
- **Personalized Learner Dashboard**: Tracks total quizzes taken, average scores, topics explored, achievement badges, and identifies strongest/weakest topics with graceful blank states for new users.
- **JWT Authentication & Security**: Secure registration, email regex validation, strong password enforcement, and encrypted password storage with `bcrypt`.
- **Clean Responsive UI**: Eco-themed sidebar layout and responsive animations built with React.

---

## 🛠️ Tech Stack

- **Frontend**: React.js, Vite, Lucide-React, CSS3
- **Backend**: FastAPI (Python), Uvicorn, Pydantic
- **AI Engine**: Groq Cloud API (`openai/gpt-oss-120b`)
- **Authentication**: JWT (JSON Web Tokens), Passlib (Bcrypt)
- **Database**: SQLite3

---

## 🚀 Getting Started

### 1. Prerequisites
- **Node.js** (v18+) & **npm**
- **Python** (v3.10+)
- A valid **Groq API Key** (from [console.groq.com](https://console.groq.com))

---

### 2. Backend Setup

1. Open a terminal and navigate to the `backend/` folder:
   ```bash
   cd backend
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   # On Windows:
   .\venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Configure your environment variables:
   - Create a `.env` file in `backend/` based on `.env.example`:
     ```env
     GROQ_API_KEY=your_groq_api_key_here
     PORT=8000
     AI_PROVIDER=groq
     JWT_SECRET=your_jwt_secret_key_here
     JWT_ALGORITHM=HS256
     ACCESS_TOKEN_EXPIRE_MINUTES=1440
     ```
5. Run the FastAPI development server:
   ```bash
   uvicorn main:app --reload --port 8000
   ```
   The backend API will be running at `http://localhost:8000`.

---

### 3. Frontend Setup

1. Open a new terminal and navigate to the `frontend/` folder:
   ```bash
   cd frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Start the Vite development server:
   ```bash
   npm run dev
   ```
   Open `http://localhost:5173` in your browser.

---

## 📂 Project Structure

```
├── backend/
│   ├── db/                 # SQLite database and query helpers
│   ├── providers/          # AI provider implementations (Groq, Gemini, Mock)
│   ├── routes/             # FastAPI API endpoints (auth, quiz, history)
│   ├── schemas/            # Pydantic request/response schemas
│   ├── services/           # AI orchestration service
│   ├── utils/              # Security and topic validation logic
│   ├── .env.example        # Environment variable template
│   ├── main.py             # FastAPI entrypoint
│   └── requirements.txt    # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── components/     # Reusable components (Sidebar, etc.)
│   │   ├── pages/          # Pages (Landing, Login, Signup, Dashboard, CreateQuiz, Quiz, Results)
│   │   ├── services/       # Frontend API client
│   │   ├── App.jsx         # App router and layout
│   │   └── main.jsx        # React entrypoint
│   ├── package.json
│   └── vite.config.js
└── README.md
```

---

## 📜 License
This project is developed for academic and educational purposes.

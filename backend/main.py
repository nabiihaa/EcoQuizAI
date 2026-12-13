import os
import sys
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Ensure backend folder is in python path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

load_dotenv()

app = FastAPI(
    title="EcoQuizAI Backend",
    description="FastAPI service for generating AI-powered environmental quizzes",
    version="1.0.0"
)

# CORS Middleware setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from routes.quiz import router as quiz_router
from routes.auth import router as auth_router
from routes.history import router as history_router

app.include_router(quiz_router)
app.include_router(auth_router)
app.include_router(history_router)

from utils.groq_client import is_groq_configured

@app.get("/")
def read_root():
    return {
        "app": "EcoQuizAI Backend API",
        "status": "online",
        "groq_key_configured": is_groq_configured()
    }

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)

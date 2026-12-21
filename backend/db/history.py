import sqlite3
import os
import uuid
from datetime import datetime, timezone

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ecoquiz.db")

def init_history_db():
    """Initializes the quiz history SQLite table."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS quiz_history (
            id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            topic TEXT NOT NULL,
            score INTEGER NOT NULL,
            total INTEGER NOT NULL,
            percentage INTEGER NOT NULL,
            completed_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    """)
    conn.commit()
    conn.close()

# Auto initialize
init_history_db()

BADGES_DEF = [
    {
        "id": "water_guardian",
        "title": "Water Guardian",
        "icon": "💧",
        "description": "Scored 80%+ on Water Conservation",
        "condition": lambda h: any(item["percentage"] >= 80 and "water" in item["topic"].lower() for item in h)
    },
    {
        "id": "climate_champion",
        "title": "Climate Champion",
        "icon": "🌡️",
        "description": "Scored 80%+ on Climate Change",
        "condition": lambda h: any(item["percentage"] >= 80 and "climate" in item["topic"].lower() for item in h)
    },
    {
        "id": "biodiversity_protector",
        "title": "Biodiversity Protector",
        "icon": "🌿",
        "description": "Scored 80%+ on Biodiversity",
        "condition": lambda h: any(item["percentage"] >= 80 and "biodiversity" in item["topic"].lower() for item in h)
    },
    {
        "id": "clean_energy_pioneer",
        "title": "Clean Energy Pioneer",
        "icon": "⚡",
        "description": "Scored 80%+ on Renewable Energy",
        "condition": lambda h: any(
            item["percentage"] >= 80 and ("renewable" in item["topic"].lower() or "energy" in item["topic"].lower())
            for item in h
        )
    },
    {
        "id": "zero_waste_hero",
        "title": "Zero Waste Hero",
        "icon": "♻️",
        "description": "Scored 80%+ on Waste Management",
        "condition": lambda h: any(item["percentage"] >= 80 and "waste" in item["topic"].lower() for item in h)
    },
    {
        "id": "master_environmentalist",
        "title": "Master Environmentalist",
        "icon": "🏆",
        "description": "Achieved a 100% Perfect Quiz Score",
        "condition": lambda h: any(item["percentage"] == 100 for item in h)
    },
    {
        "id": "eco_scholar",
        "title": "Eco Scholar",
        "icon": "🌟",
        "description": "Completed 5 or more quizzes",
        "condition": lambda h: len(h) >= 5
    },
]

def calculate_user_badges(history: list[dict]) -> list[dict]:
    badges = []
    for b in BADGES_DEF:
        unlocked = b["condition"](history)
        badges.append({
            "id": b["id"],
            "title": b["title"],
            "icon": b["icon"],
            "description": b["description"],
            "unlocked": unlocked
        })
    return badges

def save_quiz_result(user_id: str, topic: str, score: int, total: int, percentage: int) -> dict:
    """Saves a completed quiz result to database for an authenticated user."""
    result_id = str(uuid.uuid4())
    completed_at = datetime.now(timezone.utc).isoformat()

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO quiz_history (id, user_id, topic, score, total, percentage, completed_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (result_id, user_id, topic.strip(), score, total, percentage, completed_at))
    conn.commit()
    conn.close()

    return {
        "id": result_id,
        "user_id": user_id,
        "topic": topic.strip(),
        "score": score,
        "total": total,
        "percentage": percentage,
        "completed_at": completed_at
    }

def get_user_quiz_history(user_id: str) -> list[dict]:
    """Retrieves all past quiz attempts for a user ordered by most recent."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM quiz_history WHERE user_id = ? ORDER BY completed_at DESC
    """, (user_id,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_user_stats(user_id: str) -> dict:
    """Calculates summary performance metrics and badges for a user."""
    history = get_user_quiz_history(user_id)
    badges = calculate_user_badges(history)

    if not history:
        return {
            "quizzes_taken": 0,
            "average_score": 0,
            "topics_explored": 0,
            "strongest_topic": None,
            "weakest_topic": None,
            "recent_quizzes": [],
            "badges": badges
        }

    total_quizzes = len(history)
    avg_score = round(sum(item["percentage"] for item in history) / total_quizzes)

    # Compute performance per topic
    topic_map = {}
    for item in history:
        t = item["topic"]
        if t not in topic_map:
            topic_map[t] = []
        topic_map[t].append(item["percentage"])

    topic_averages = {t: round(sum(scores) / len(scores)) for t, scores in topic_map.items()}

    sorted_topics = sorted(topic_averages.items(), key=lambda x: x[1], reverse=True)
    strongest = sorted_topics[0] if sorted_topics else None
    weakest = sorted_topics[-1] if len(sorted_topics) > 1 else None

    return {
        "quizzes_taken": total_quizzes,
        "average_score": avg_score,
        "topics_explored": len(topic_map),
        "strongest_topic": {"topic": strongest[0], "score": strongest[1]} if strongest else None,
        "weakest_topic": {"topic": weakest[0], "score": weakest[1]} if weakest else None,
        "recent_quizzes": history[:10],
        "badges": badges
    }

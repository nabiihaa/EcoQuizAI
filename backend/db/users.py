import sqlite3
import os
import uuid
from datetime import datetime, timezone

DB_PATH = os.getenv("ECOQUIZ_DB_PATH") or os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "ecoquiz.db"
)

def init_db():
    """Initializes the SQLite database tables if they do not exist."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            hashed_password TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

# Auto-initialize DB on module load
init_db()

def get_user_by_email(email: str) -> dict | None:
    """Finds user by email address."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE LOWER(email) = LOWER(?)", (email.strip(),))
    row = cursor.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None

def get_user_by_id(user_id: str) -> dict | None:
    """Finds user by UUID."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return dict(row)
    return None

def create_user(name: str, email: str, hashed_password: str) -> dict:
    """Creates a new user record in the database."""
    user_id = str(uuid.uuid4())
    created_at = datetime.now(timezone.utc).isoformat()
    clean_email = email.strip().lower()
    clean_name = name.strip()

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO users (id, name, email, hashed_password, created_at) VALUES (?, ?, ?, ?, ?)",
        (user_id, clean_name, clean_email, hashed_password, created_at)
    )
    conn.commit()
    conn.close()

    return {
        "id": user_id,
        "name": clean_name,
        "email": clean_email,
        "created_at": created_at
    }

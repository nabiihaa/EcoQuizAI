# Database

EcoQuizAI uses a single SQLite file at `backend/db/ecoquiz.db`, or at the path in `ECOQUIZ_DB_PATH` if that is set (the test runner uses this for a throwaway database). Tables are created automatically when `db/users.py` and `db/history.py` are first imported. To reset all data, stop the backend and delete the file.

## Tables

```mermaid
erDiagram
    users ||--o{ quiz_history : takes
    users {
        TEXT id PK "UUID v4"
        TEXT name
        TEXT email UK "stored lower-case"
        TEXT hashed_password "bcrypt"
        TEXT created_at "ISO 8601, UTC"
    }
    quiz_history {
        TEXT id PK "UUID v4"
        TEXT user_id FK
        TEXT topic
        INTEGER score
        INTEGER total
        INTEGER percentage
        TEXT completed_at "ISO 8601, UTC"
    }
```

Passwords are hashed with bcrypt and a per-password salt. Inputs longer than 72 bytes are truncated, which is bcrypt's limit.

## Dashboard statistics

`get_user_stats(user_id)` in `db/history.py` computes everything on the fly from the user's history:

| Field | How it is calculated |
|---|---|
| `quizzes_taken` | Number of saved results |
| `average_score` | Mean of all percentages, rounded |
| `topics_explored` | Number of distinct topic strings |
| `strongest_topic` | Topic with the highest average percentage |
| `weakest_topic` | Topic with the lowest average, only when 2+ topics exist |
| `recent_quizzes` | Latest 10 results |

Topics are grouped by their exact text, so "Climate change" and "Climate Change" count separately.

## Badges

Defined in `BADGES_DEF` in `db/history.py`. Each one is a condition over the full history:

| Badge | Unlocked when |
|---|---|
| 💧 Water Guardian | 80%+ on a topic containing "water" |
| 🌡️ Climate Champion | 80%+ on a topic containing "climate" |
| 🌿 Biodiversity Protector | 80%+ on a topic containing "biodiversity" |
| ⚡ Clean Energy Pioneer | 80%+ on a topic containing "renewable" or "energy" |
| ♻️ Zero Waste Hero | 80%+ on a topic containing "waste" |
| 🏆 Master Environmentalist | Any quiz at 100% |
| 🌟 Eco Scholar | 5 or more quizzes completed |

To add a badge, append a dict with `id`, `title`, `icon`, `description` and a `condition` lambda that takes the history list.

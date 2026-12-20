import os
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

if "groq" not in sys.modules:
    try:
        import groq  # noqa: F401
    except ImportError:
        _fake_groq = types.ModuleType("groq")
        _fake_groq.Groq = MagicMock()
        sys.modules["groq"] = _fake_groq

import db.history as history_db
import db.users as users_db
from main import app


class TestEcoQuizAPI(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.test_db_path = os.path.join(self.tmpdir.name, "test_ecoquiz.db")

        self.orig_users_db = users_db.DB_PATH
        self.orig_history_db = history_db.DB_PATH
        users_db.DB_PATH = self.test_db_path
        history_db.DB_PATH = self.test_db_path

        users_db.init_db()
        history_db.init_history_db()

        self.env_patcher = patch.dict(os.environ, {"AI_PROVIDER": "mock"})
        self.env_patcher.start()
        self.client = TestClient(app)

    def tearDown(self):
        self.env_patcher.stop()
        users_db.DB_PATH = self.orig_users_db
        history_db.DB_PATH = self.orig_history_db
        self.tmpdir.cleanup()

    def _register_user(
        self,
        name="Nabiha Test",
        email="nabiha.test@example.com",
        password="EcoPassword!123",
    ):
        return self.client.post(
            "/api/auth/register",
            json={"name": name, "email": email, "password": password},
        )

    def test_health_root(self):
        res = self.client.get("/")
        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertEqual(body["status"], "online")
        self.assertIn("groq_key_configured", body)

    def test_register_login_and_me_flow(self):
        reg = self._register_user()
        self.assertEqual(reg.status_code, 201)
        token = reg.json()["access_token"]
        self.assertEqual(reg.json()["user"]["email"], "nabiha.test@example.com")

        # Duplicate registration rejected
        dup = self._register_user()
        self.assertEqual(dup.status_code, 400)

        # Login succeeds
        login = self.client.post(
            "/api/auth/login",
            json={"email": "nabiha.test@example.com", "password": "EcoPassword!123"},
        )
        self.assertEqual(login.status_code, 200)
        self.assertIn("access_token", login.json())

        # Wrong password rejected
        bad_login = self.client.post(
            "/api/auth/login",
            json={"email": "nabiha.test@example.com", "password": "WrongPassword!123"},
        )
        self.assertEqual(bad_login.status_code, 401)

        # Protected /me endpoint
        me = self.client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.json()["name"], "Nabiha Test")

        # Unauthenticated /me rejected
        unauth = self.client.get("/api/auth/me")
        self.assertIn(unauth.status_code, (401, 403))

    def test_register_rejects_invalid_email_and_weak_password(self):
        whitespace_name = self._register_user(name="  ", email="valid@example.com")
        self.assertEqual(whitespace_name.status_code, 400)

        bad_email = self._register_user(email="xy#@gmail.com")
        self.assertEqual(bad_email.status_code, 400)

        weak_pwd = self._register_user(email="valid@example.com", password="weak")
        self.assertEqual(weak_pwd.status_code, 400)

    def test_validate_topic_endpoint(self):
        ok = self.client.post(
            "/api/quiz/validate-topic", json={"topic": "Water Conservation"}
        )
        self.assertEqual(ok.status_code, 200)
        self.assertTrue(ok.json()["is_valid"])

        gibberish = self.client.post(
            "/api/quiz/validate-topic", json={"topic": "asdfghjkl"}
        )
        self.assertEqual(gibberish.status_code, 200)
        self.assertFalse(gibberish.json()["is_valid"])

        with patch(
            "routes.quiz.validate_environmental_topic",
            return_value=(False, "Off-topic request."),
        ):
            off_topic = self.client.post(
                "/api/quiz/validate-topic", json={"topic": "celebrity gossip"}
            )
            self.assertEqual(off_topic.status_code, 200)
            self.assertFalse(off_topic.json()["is_valid"])

    def test_generate_quiz_with_mock_provider(self):
        res = self.client.post(
            "/api/quiz/generate",
            json={
                "topic": "Water Conservation",
                "difficulty": "beginner",
                "question_count": 5,
                "learning_goal": "Sustainability",
                "target_audience": "kids",
            },
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data["topic"], "Water Conservation")
        self.assertEqual(data["target_audience"], "kids")
        self.assertEqual(len(data["questions"]), 5)
        for q in data["questions"]:
            self.assertEqual(len(q["options"]), 4)
            self.assertIn(q["correctAnswer"], q["options"])
            self.assertTrue(q["explanation"])

    def test_generate_quiz_rejects_invalid_topic(self):
        res = self.client.post(
            "/api/quiz/generate",
            json={"topic": "lorem ipsum", "question_count": 5},
        )
        self.assertEqual(res.status_code, 400)

        bad_count = self.client.post(
            "/api/quiz/generate",
            json={"topic": "Water Conservation", "question_count": 25},
        )
        self.assertEqual(bad_count.status_code, 422)

    def test_history_save_and_dashboard_stats(self):
        reg = self._register_user()
        token = reg.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Blank state
        blank = self.client.get("/api/history/dashboard", headers=headers)
        self.assertEqual(blank.status_code, 200)
        self.assertEqual(blank.json()["quizzes_taken"], 0)
        self.assertIsNone(blank.json()["strongest_topic"])

        # Reject out-of-range result bounds
        bad_pct = self.client.post(
            "/api/history/save",
            headers=headers,
            json={"topic": "Water Conservation", "score": 5, "total": 5, "percentage": 150},
        )
        self.assertEqual(bad_pct.status_code, 422)

        # Save two quiz results (lowercase topic tests case-insensitive badge matching)
        r1 = self.client.post(
            "/api/history/save",
            headers=headers,
            json={"topic": "water conservation", "score": 5, "total": 5, "percentage": 100},
        )
        self.assertEqual(r1.status_code, 201)

        r2 = self.client.post(
            "/api/history/save",
            headers=headers,
            json={"topic": "Climate Change", "score": 3, "total": 5, "percentage": 60},
        )
        self.assertEqual(r2.status_code, 201)

        dash = self.client.get("/api/history/dashboard", headers=headers)
        self.assertEqual(dash.status_code, 200)
        stats = dash.json()
        self.assertEqual(stats["quizzes_taken"], 2)
        self.assertEqual(stats["average_score"], 80)
        self.assertEqual(stats["topics_explored"], 2)
        self.assertEqual(stats["strongest_topic"]["topic"], "water conservation")
        self.assertEqual(stats["weakest_topic"]["topic"], "Climate Change")

        unlocked = {b["id"] for b in stats["badges"] if b["unlocked"]}
        self.assertIn("water_guardian", unlocked)
        self.assertIn("master_environmentalist", unlocked)


if __name__ == "__main__":
    unittest.main()

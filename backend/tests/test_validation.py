import os
import sys
import types
import unittest
from datetime import timedelta
from pathlib import Path
from unittest.mock import MagicMock, patch

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from utils.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from utils.validation import (
    AIConfigurationError,
    _check_gibberish,
    validate_email_format,
    validate_environmental_topic,
    validate_password_strength,
)


class TestEmailValidation(unittest.TestCase):
    def test_valid_emails_pass(self):
        for email in [
            "learner@example.com",
            "eco.user+1@bmsit.ac.in",
            "student_99@green-tech.org",
        ]:
            validate_email_format(email)

    def test_invalid_emails_raise(self):
        invalid_cases = [
            "",
            "plainaddress",
            "xy#@gmail.com",
            "xyz@#.com",
            "user@domain",
            "user@domain.c",
        ]
        for email in invalid_cases:
            with self.subTest(email=email):
                with self.assertRaises(ValueError):
                    validate_email_format(email)


class TestPasswordValidation(unittest.TestCase):
    def test_strong_password_passes(self):
        validate_password_strength("EcoQuiz@2026")

    def test_weak_passwords_raise(self):
        weak_cases = [
            "",
            "Short1!",
            "alllowercase1!",
            "ALLUPPERCASE1!",
            "NoDigitsHere!",
            "NoSpecialChar123",
        ]
        for pwd in weak_cases:
            with self.subTest(pwd=pwd):
                with self.assertRaises(ValueError):
                    validate_password_strength(pwd)


class TestSecurityHelpers(unittest.TestCase):
    def test_password_hash_and_verify(self):
        hashed = hash_password("StrongPass!123")
        self.assertNotEqual(hashed, "StrongPass!123")
        self.assertTrue(verify_password("StrongPass!123", hashed))
        self.assertFalse(verify_password("WrongPass!123", hashed))

    def test_jwt_encode_and_decode(self):
        token = create_access_token({"sub": "user-123", "email": "a@b.com"})
        payload = decode_access_token(token)
        self.assertEqual(payload["sub"], "user-123")
        self.assertEqual(payload["email"], "a@b.com")

    def test_expired_jwt_raises(self):
        token = create_access_token(
            {"sub": "user-123"}, expires_delta=timedelta(seconds=-5)
        )
        with self.assertRaises(ValueError):
            decode_access_token(token)

    def test_tampered_jwt_raises(self):
        with self.assertRaises(ValueError):
            decode_access_token("not.a.valid.jwt")


class TestTopicValidation(unittest.TestCase):
    def test_gibberish_checks(self):
        self.assertIsNotNone(_check_gibberish("a"))
        self.assertIsNotNone(_check_gibberish("x" * 81))
        self.assertIsNotNone(_check_gibberish("aaaaa"))
        self.assertIsNotNone(_check_gibberish("12345"))
        self.assertIsNotNone(_check_gibberish("lorem ipsum dolor"))
        self.assertIsNotNone(_check_gibberish("bcdfg"))
        self.assertIsNotNone(_check_gibberish("asdfghjkl"))
        self.assertIsNone(_check_gibberish("EV"))
        self.assertIsNone(_check_gibberish("Solar Energy"))

    def test_empty_topic_rejected(self):
        valid, reason = validate_environmental_topic("")
        self.assertFalse(valid)
        self.assertIn("empty", reason.lower())

    def test_preset_topics_accepted_without_api(self):
        for topic in ["Water Conservation", "climate change", "Renewable Energy"]:
            with self.subTest(topic=topic):
                valid, _ = validate_environmental_topic(topic)
                self.assertTrue(valid)

    @patch("utils.groq_client.get_groq_api_key", return_value="")
    def test_missing_api_key_raises_config_error(self, _mock_key):
        with self.assertRaises(AIConfigurationError):
            validate_environmental_topic("electric vehicles")

    @patch("utils.groq_client.get_groq_api_key", return_value="fake-groq-key")
    def test_groq_valid_topic_accepted(self, _mock_key):
        fake_response = MagicMock()
        fake_response.choices = [
            MagicMock(message=MagicMock(content='{"is_valid": true, "reason": "Related to clean transit."}'))
        ]
        fake_client = MagicMock()
        fake_client.chat.completions.create.return_value = fake_response

        fake_groq_mod = types.ModuleType("groq")
        fake_groq_mod.Groq = MagicMock(return_value=fake_client)

        with patch.dict(sys.modules, {"groq": fake_groq_mod}):
            valid, reason = validate_environmental_topic("electric vehicles")
        self.assertTrue(valid)
        self.assertIn("Valid", reason)

    @patch("utils.groq_client.get_groq_api_key", return_value="fake-groq-key")
    def test_groq_off_topic_rejected(self, _mock_key):
        fake_response = MagicMock()
        fake_response.choices = [
            MagicMock(message=MagicMock(content='{"is_valid": false, "reason": "Unrelated to sustainability."}'))
        ]
        fake_client = MagicMock()
        fake_client.chat.completions.create.return_value = fake_response

        fake_groq_mod = types.ModuleType("groq")
        fake_groq_mod.Groq = MagicMock(return_value=fake_client)

        with patch.dict(sys.modules, {"groq": fake_groq_mod}):
            valid, reason = validate_environmental_topic("video game cheats")
        self.assertFalse(valid)
        self.assertIn("Unrelated", reason)

    @patch("utils.groq_client.get_groq_api_key", return_value="bad-key")
    def test_groq_401_raises_config_error(self, _mock_key):
        fake_client = MagicMock()
        fake_client.chat.completions.create.side_effect = RuntimeError("Error code: 401 - invalid_api_key")

        fake_groq_mod = types.ModuleType("groq")
        fake_groq_mod.Groq = MagicMock(return_value=fake_client)

        with patch.dict(sys.modules, {"groq": fake_groq_mod}):
            with self.assertRaises(AIConfigurationError):
                validate_environmental_topic("solar panels")

    @patch("utils.groq_client.get_groq_api_key", return_value="fake-groq-key")
    def test_transient_outage_uses_fallback_eco_words(self, _mock_key):
        fake_client = MagicMock()
        fake_client.chat.completions.create.side_effect = TimeoutError("network timeout")

        fake_groq_mod = types.ModuleType("groq")
        fake_groq_mod.Groq = MagicMock(return_value=fake_client)

        with patch.dict(sys.modules, {"groq": fake_groq_mod}):
            valid, _ = validate_environmental_topic("solar panels")
            self.assertTrue(valid)

            with self.assertRaises(RuntimeError):
                validate_environmental_topic("video game cheats")


if __name__ == "__main__":
    unittest.main()

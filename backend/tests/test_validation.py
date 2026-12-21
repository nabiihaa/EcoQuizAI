import sys
import unittest
from datetime import timedelta
from pathlib import Path
from unittest.mock import patch

import httpx
from groq import Groq

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from utils import groq_client
from utils.groq_client import AIConfigurationError, AIUnavailableError
from utils.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from utils.validation import (
    _check_gibberish,
    validate_email_format,
    validate_environmental_topic,
    validate_password_strength,
)


def _mock_groq_transport(*outcomes):
    calls = []

    def respond(request):
        idx = len(calls)
        calls.append(request)
        outcome = outcomes[min(idx, len(outcomes) - 1)]
        if isinstance(outcome, Exception):
            raise outcome
        return outcome

    def factory(**kwargs):
        return Groq(**kwargs, http_client=httpx.Client(transport=httpx.MockTransport(respond)))

    return patch.object(groq_client, "Groq", side_effect=factory)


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

    @patch.object(groq_client, "get_groq_api_key", return_value="")
    def test_missing_api_key_raises_config_error(self, _mock_key):
        with self.assertRaises(AIConfigurationError):
            validate_environmental_topic("electric vehicles")

    @patch.object(groq_client, "get_groq_api_key", return_value="fake-groq-key")
    def test_groq_valid_topic_accepted(self, _mock_key):
        ok_resp = httpx.Response(
            200,
            json={"choices": [{"message": {"content": '{"is_valid": true, "reason": "Related to clean transit."}'}}]},
        )
        with _mock_groq_transport(ok_resp):
            valid, reason = validate_environmental_topic("electric vehicles")
        self.assertTrue(valid)
        self.assertIn("Valid", reason)

    @patch.object(groq_client, "get_groq_api_key", return_value="fake-groq-key")
    def test_groq_off_topic_rejected(self, _mock_key):
        bad_resp = httpx.Response(
            200,
            json={"choices": [{"message": {"content": '{"is_valid": false, "reason": "Unrelated to sustainability."}'}}]},
        )
        with _mock_groq_transport(bad_resp):
            valid, reason = validate_environmental_topic("video game cheats")
        self.assertFalse(valid)
        self.assertIn("Unrelated", reason)

    @patch.object(groq_client, "get_groq_api_key", return_value="bad-key")
    def test_groq_401_raises_config_error(self, _mock_key):
        err_resp = httpx.Response(401, json={"error": {"message": "invalid_api_key"}})
        with _mock_groq_transport(err_resp):
            with self.assertRaises(AIConfigurationError):
                validate_environmental_topic("solar panels")

    @patch.object(groq_client, "get_groq_api_key", return_value="fake-groq-key")
    def test_transient_outage_uses_fallback_eco_words(self, _mock_key):
        with _mock_groq_transport(httpx.ConnectError("network timeout")):
            valid, _ = validate_environmental_topic("solar panels")
            self.assertTrue(valid)

            with self.assertRaises(AIUnavailableError):
                validate_environmental_topic("video game cheats")


if __name__ == "__main__":
    unittest.main()

import json
import unittest
from contextlib import ExitStack
from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient
from groq import Groq

from main import app
from utils import groq_client


PRIVATE_PROVIDER_DETAIL = "private-provider-detail"
VALID_QUESTION = {
    "question": "Which action conserves water at home?",
    "options": ["Fix leaking taps", "Take longer showers", "Water at noon", "Leave taps running"],
    "correctAnswer": "Fix leaking taps",
}


def completion(content: str | None) -> httpx.Response:
    return httpx.Response(200, json={"choices": [{"message": {"content": content}}]})


def provider_error(status: int, **fields) -> httpx.Response:
    return httpx.Response(status, json={"error": {"message": PRIVATE_PROVIDER_DETAIL, **fields}})


class AIProviderErrorTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.addCleanup(self.client.close)
        self.requests = []
        patches = ExitStack()
        self.addCleanup(patches.close)
        patches.enter_context(patch.dict("os.environ", {"AI_PROVIDER": "groq"}))
        self.key = patches.enter_context(patch.object(groq_client, "get_groq_api_key", return_value="test-key"))

    def mock_groq(self, *outcomes):
        def respond(request):
            self.requests.append(request)
            outcome = outcomes[len(self.requests) - 1]
            if isinstance(outcome, Exception):
                raise outcome
            return outcome

        def client_factory(**kwargs):
            return Groq(**kwargs, http_client=httpx.Client(transport=httpx.MockTransport(respond)))

        return patch.object(groq_client, "Groq", side_effect=client_factory)

    def generate(self, topic="Water Conservation", count=1):
        return self.client.post("/api/quiz/generate", json={"topic": topic, "question_count": count})

    def validate(self, topic="Building design"):
        return self.client.post("/api/quiz/validate-topic", json={"topic": topic})

    def test_missing_key_does_not_contact_groq(self):
        self.key.return_value = ""
        with self.mock_groq() as factory:
            responses = (self.validate(), self.generate())
        for response in responses:
            self.assertEqual(response.status_code, 503)
            self.assertIn("contact the site administrator", response.json()["detail"])
        factory.assert_not_called()

    def test_rejected_credentials_stop_after_one_model_and_hide_provider_details(self):
        for status in (401, 403):
            for endpoint in (self.validate, self.generate):
                with self.subTest(status=status, endpoint=endpoint.__name__):
                    self.requests.clear()
                    with self.mock_groq(provider_error(status)), self.assertLogs("utils.groq_client") as logs:
                        response = endpoint()
                    self.assertEqual(response.status_code, 503)
                    self.assertEqual(len(self.requests), 1)
                    self.assertNotIn(PRIVATE_PROVIDER_DETAIL, response.text)
                    self.assertNotIn(PRIVATE_PROVIDER_DETAIL, " ".join(logs.output))

    def test_timeout_returns_504_without_sdk_retries(self):
        for endpoint, timeout in ((self.validate, 8.0), (self.generate, 20.0)):
            with self.subTest(endpoint=endpoint.__name__):
                self.requests.clear()
                with self.mock_groq(httpx.ReadTimeout(PRIVATE_PROVIDER_DETAIL)):
                    response = endpoint()
                self.assertEqual(response.status_code, 504)
                self.assertEqual(len(self.requests), 1)
                self.assertEqual(self.requests[0].extensions["timeout"]["read"], timeout)
                self.assertNotIn(PRIVATE_PROVIDER_DETAIL, response.text)

    def test_connection_failure_keeps_topic_keyword_fallback(self):
        with self.mock_groq(httpx.ConnectError(PRIVATE_PROVIDER_DETAIL)):
            response = self.validate("Solar panels")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["is_valid"])

    def test_provider_outage_and_rate_limit_have_safe_messages(self):
        for status, message in ((429, "rate limited"), (503, "temporarily unavailable")):
            with self.subTest(status=status):
                self.requests.clear()
                model_count = len(groq_client.GROQ_TEXT_MODELS)
                with self.mock_groq(*(provider_error(status) for _ in range(model_count))):
                    response = self.generate()
                self.assertEqual(response.status_code, 503)
                self.assertIn(message, response.json()["detail"])
                self.assertNotIn(PRIVATE_PROVIDER_DETAIL, response.text)
                self.assertEqual(len(self.requests), model_count)

    def test_generation_uses_next_model_after_bad_json_or_incomplete_quiz(self):
        good_quiz = json.dumps({"questions": [
            VALID_QUESTION,
            {**VALID_QUESTION, "question": "How can you save water outdoors?"},
        ]})
        with self.mock_groq(
            provider_error(400, code="json_validate_failed"),
            completion("invalid JSON"),
            completion(json.dumps({"questions": [VALID_QUESTION]})),
            completion(f"```json\n{good_quiz}\n```"),
        ):
            response = self.generate(count=2)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()["questions"]), 2)
        self.assertEqual(
            [json.loads(request.content)["model"] for request in self.requests],
            groq_client.GROQ_TEXT_MODELS,
        )

    def test_empty_quizzes_return_502(self):
        with self.mock_groq(*(completion(None) for _ in groq_client.GROQ_TEXT_MODELS)):
            response = self.generate()
        self.assertEqual(response.status_code, 502)
        self.assertIn("invalid response", response.json()["detail"])

    def test_explicit_mock_generation_keeps_working_without_credentials(self):
        self.key.return_value = ""
        with patch.dict("os.environ", {"AI_PROVIDER": "mock"}), self.mock_groq() as factory:
            response = self.generate()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()["questions"]), 1)
        factory.assert_not_called()

    def test_invalid_classifications_return_502_even_for_keyword_matches(self):
        with self.mock_groq(*(completion("{}") for _ in groq_client.GROQ_VALIDATOR_MODELS)):
            response = self.validate("Solar panels")
        self.assertEqual(response.status_code, 502)
        self.assertIn("invalid response", response.json()["detail"])

    def test_validation_retries_non_boolean_classification(self):
        with self.mock_groq(
            completion('{"is_valid": "false"}'),
            completion('{"is_valid": false, "reason": "Unrelated topic"}'),
        ):
            response = self.generate(topic="Movie reviews")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["detail"], "Unrelated topic")
        self.assertEqual(len(self.requests), 2)

    def test_unexpected_failure_has_generic_detail(self):
        with patch("routes.quiz.ai_service.generate_quiz", side_effect=RuntimeError(PRIVATE_PROVIDER_DETAIL)):
            response = self.generate()
        self.assertEqual(response.status_code, 500)
        self.assertNotIn(PRIVATE_PROVIDER_DETAIL, response.text)

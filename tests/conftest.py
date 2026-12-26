"""Shared setup: pytest loads this file before the tests."""
import json
import os

import pytest

# Fake settings, so the tests never use the real key or reach the real model
os.environ["LLM_API_KEY"] = "test-key"
os.environ["LLM_BASE_URL"] = "http://model.invalid/"
os.environ["LLM_MODEL"] = "test-model"

import generator  # noqa: E402  (must come after the settings above)

VALID_ANSWER = json.dumps(
    {
        "test_cases": [
            {
                "id": "TC-1",
                "title": "Horn sounds while pressed",
                "type": "positive",
                "steps": ["Press the horn button"],
                "expected_result": "The horn sounds",
            }
        ]
    }
)


class FakeModel:
    """Stands in for Gemini: gives the prepared answers in order."""

    def __init__(self):
        self.answers = [VALID_ANSWER]
        self.calls = []

    def __call__(self, messages):
        self.calls.append(list(messages))
        answer = self.answers[len(self.calls) - 1]
        if isinstance(answer, Exception):
            raise answer
        return answer


@pytest.fixture
def fake_model(monkeypatch):
    fake = FakeModel()
    monkeypatch.setattr(generator, "call_model", fake)
    return fake

"""Tests for the endpoints and status codes in main.py."""
import httpx
import openai
import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)  # calls the API directly, no running server needed
URL = "/generate-testcases"
REQUEST = httpx.Request("POST", "http://model.invalid/")


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_valid_requirement_returns_test_cases(fake_model):
    response = client.post(URL, json={"requirement": "The horn shall sound."})

    assert response.status_code == 200
    assert response.json()["test_cases"][0]["id"] == "TC-1"
    # The requirement really reached the model
    assert fake_model.calls[0][-1]["content"] == "The horn shall sound."


@pytest.mark.parametrize(
    "body",
    [{"requirement": ""}, {"requirement": "   "}, {}, {"requirement": "a" * 2001}],
    ids=["empty", "only spaces", "missing", "too long"],
)
def test_bad_requirement_is_rejected_without_calling_the_model(fake_model, body):
    response = client.post(URL, json=body)

    assert response.status_code == 422
    assert fake_model.calls == []


def test_model_timeout_returns_503(fake_model):
    fake_model.answers = [openai.APITimeoutError(REQUEST)]

    response = client.post(URL, json={"requirement": "The horn shall sound."})

    assert response.status_code == 503


def test_rate_limit_returns_503(fake_model):
    error = openai.RateLimitError("busy", response=httpx.Response(429, request=REQUEST), body=None)
    fake_model.answers = [error]

    response = client.post(URL, json={"requirement": "The horn shall sound."})

    assert response.status_code == 503


def test_unusable_model_answers_return_502(fake_model):
    fake_model.answers = ["not JSON"] * 3

    response = client.post(URL, json={"requirement": "The horn shall sound."})

    assert response.status_code == 502

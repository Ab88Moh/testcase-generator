"""Tests for the validation and retry logic in generator.py."""
import pytest

import generator
from conftest import VALID_ANSWER


def test_valid_answer_is_accepted_first_time(fake_model):
    result = generator.generate_test_cases("The horn shall sound.")

    assert result.test_cases[0].id == "TC-1"
    assert len(fake_model.calls) == 1


@pytest.mark.parametrize(
    "bad_answer",
    [
        "Here are your test cases!",
        VALID_ANSWER[:40],
        VALID_ANSWER.replace("positive", "happy"),
        '{"test_cases": []}',
        "",
    ],
    ids=["plain text", "cut-off JSON", "unknown type", "empty list", "empty answer"],
)
def test_invalid_answer_is_retried(fake_model, bad_answer):
    fake_model.answers = [bad_answer, VALID_ANSWER]

    result = generator.generate_test_cases("The horn shall sound.")

    assert result.test_cases[0].id == "TC-1"
    assert len(fake_model.calls) == 2
    # The second request tells the model what was wrong
    assert "invalid" in fake_model.calls[1][-1]["content"]


def test_gives_up_after_three_invalid_answers(fake_model):
    fake_model.answers = ["not JSON"] * 10

    with pytest.raises(generator.InvalidModelOutput):
        generator.generate_test_cases("The horn shall sound.")

    assert len(fake_model.calls) == 3

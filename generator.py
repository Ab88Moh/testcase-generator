"""Task 4: turn a requirement into test cases that are checked before use."""
import os
from typing import Literal

import openai
from dotenv import load_dotenv
from pydantic import BaseModel, Field, ValidationError

MAX_ATTEMPTS = 3

SYSTEM_PROMPT = (
    "You are an automotive test engineer. Write 3 test cases for the requirement. "
    "Never invent numbers: if a value is not in the requirement, write [TBD]."
)


# 1. The shape we accept. Anything else is rejected.
class TestCase(BaseModel):
    id: str = Field(pattern=r"^TC-\d+$")
    title: str = Field(min_length=1)
    type: Literal["positive", "negative", "boundary"]
    steps: list[str] = Field(min_length=1)
    expected_result: str = Field(min_length=1)


class TestCaseList(BaseModel):
    test_cases: list[TestCase] = Field(min_length=1)


class InvalidModelOutput(Exception):
    """The model never returned valid test cases."""


load_dotenv()
client = openai.OpenAI(
    api_key=os.environ["LLM_API_KEY"],
    base_url=os.environ["LLM_BASE_URL"],
    timeout=30,
    max_retries=1,
)


# 2. Ask the model for JSON in that shape
def call_model(messages):
    response = client.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        messages=messages,
        temperature=0.2,
        max_tokens=2000,
        response_format={
            "type": "json_schema",
            "json_schema": {"name": "test_cases", "schema": TestCaseList.model_json_schema()},
        },
    )
    return response.choices[0].message.content or ""


# 3. Check the answer. If it is invalid, tell the model why and try again.
def generate_test_cases(requirement):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": requirement},
    ]
    for attempt in range(1, MAX_ATTEMPTS + 1):
        answer = call_model(messages)
        try:
            return TestCaseList.model_validate_json(answer)
        except ValidationError as error:
            print(f"Attempt {attempt}: invalid answer ({error.error_count()} problem(s))")
            messages += [
                {"role": "assistant", "content": answer or "(empty)"},
                {"role": "user", "content": f"That was invalid:\n{error}\nReturn corrected JSON only."},
            ]
    raise InvalidModelOutput(f"No valid answer after {MAX_ATTEMPTS} attempts")


if __name__ == "__main__":
    result = generate_test_cases(
        "The window regulator shall stop and reverse when an obstacle "
        "is detected while closing (anti-pinch)."
    )
    print(result.model_dump_json(indent=2))

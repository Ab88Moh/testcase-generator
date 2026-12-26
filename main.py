"""Task 5: the test case generator as a REST API."""
from typing import Annotated

import openai
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, StringConstraints

from generator import InvalidModelOutput, TestCaseList, generate_test_cases

app = FastAPI(title="Test Case Generator")


# What the client must send. An empty requirement gets a 422 automatically.
class GenerateRequest(BaseModel):
    requirement: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)
    ]


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/generate-testcases")
def generate(request: GenerateRequest) -> TestCaseList:
    try:
        return generate_test_cases(request.requirement)
    # 503: the model is unreachable or busy, so trying again later may work
    except (openai.APIConnectionError, openai.RateLimitError, openai.InternalServerError):
        raise HTTPException(503, "The model is not available. Try again later.")
    # 502: the model answered, but not with something we can use
    except (openai.APIStatusError, InvalidModelOutput):
        raise HTTPException(502, "The model did not return a usable answer.")

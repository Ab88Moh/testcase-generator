# Test Case Generator

A small REST API that turns a requirement into structured test cases using an LLM, and checks the answer before returning it.

I work in automotive HiL testing, where writing test cases from requirements is a regular part of the job. I built this project to learn how to use LLMs from code, and how to test software whose answers change every time.

## How it works

```text
Client → POST /generate-testcases → main.py → generator.py → LLM (Gemini)
                                                   │
                                    Pydantic checks the answer
                                    invalid → send the errors back and retry (3 attempts at most)
```

- **`main.py`**: the FastAPI service and its status codes
- **`generator.py`**: the LLM call, validation and retry
- **`tests/`**: pytest tests with a mocked model
- **`postman/`**: Postman collections and environments
- **`01_call_with_requests.py`, `02_call_with_sdk.py`**: my first steps, calling the LLM with plain HTTP and then with the OpenAI SDK

The code uses the OpenAI SDK with Gemini's OpenAI-compatible endpoint. The provider, model and key are settings in `.env`, not in the code.

## Example

Request:

```json
{ "requirement": "The horn shall sound while the horn button is pressed." }
```

Response (first of three test cases):

```json
{
  "test_cases": [
    {
      "id": "TC-001",
      "title": "Horn activation when button is pressed",
      "type": "positive",
      "steps": [
        "Ensure the vehicle power is in the ON state",
        "Press and hold the horn button",
        "Observe the horn state"
      ],
      "expected_result": "The horn shall sound continuously while the horn button is pressed."
    }
  ]
}
```

## Run it

You need Python 3.12 and a [Gemini API key](https://aistudio.google.com/apikey). The commands are for Windows PowerShell.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Put your key in `.env` after `LLM_API_KEY=`, then start the server:

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --port 8000
```

Open http://localhost:8000/docs to try it in the browser.

If the server stops with `Missing credentials`, the key in `.env` is empty.

## API

| Endpoint | Purpose |
|---|---|
| `GET /health` | Confirms the service is running |
| `POST /generate-testcases` | Returns test cases for a requirement |

| Status | Meaning |
|---|---|
| 200 | Test cases returned |
| 422 | The requirement is missing, empty or longer than 2000 characters |
| 502 | The model rejected the request or never gave a valid answer |
| 503 | The model is unavailable, busy or timed out |

## Testing

**pytest** replaces the model with a mock, so the tests are repeatable and need no server, key or network. They cover validation, retries, bad input and model failures.

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

**Postman** tests the running service with the real model. Import `postman/api-tests.postman_collection.json` and `postman/local-api.postman_environment.json`, select the **Local API** environment and run the collection. Because the wording changes on every call, these tests check the structure of the answer, not its exact text.

## Limitations

- Valid does not mean correct. The checks cover structure, not engineering content, and the model sometimes assumes things the requirement does not say. A person must review every test case.
- There is no authentication or rate limiting, so it is meant to run locally.
- Do not send confidential requirements: they go to an external provider.

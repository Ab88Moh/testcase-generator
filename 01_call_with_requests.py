"""Task 3, step 1: the Postman "Valid request", sent from Python."""
import os

import requests
from dotenv import load_dotenv

# 1. Read the settings from .env (like the Postman environment)
load_dotenv()
api_key = os.environ["LLM_API_KEY"]
base_url = os.environ["LLM_BASE_URL"].rstrip("/")
model = os.environ["LLM_MODEL"]

# 2. Build the request: URL, headers and JSON body
url = f"{base_url}/chat/completions"
headers = {"Authorization": f"Bearer {api_key}"}
body = {
    "model": model,
    "messages": [
        {"role": "system", "content": "You are an automotive test engineer. Answer briefly."},
        {
            "role": "user",
            "content": "Suggest 3 test cases for this requirement: The window regulator "
            "shall stop and reverse when an obstacle is detected while closing (anti-pinch).",
        },
    ],
}

# 3. Send it (the Send button in Postman)
try:
    response = requests.post(url, headers=headers, json=body, timeout=30)
except requests.Timeout:
    print("No answer within 30 seconds. Try again in a minute.")
    raise SystemExit(1)

# 4. Check the status code before trusting the answer
print("Status code:", response.status_code)
if response.status_code != 200:
    print("Error:", response.text)
    raise SystemExit(1)

# 5. Take the answer out of the JSON response
data = response.json()
print("\nAnswer:\n" + data["choices"][0]["message"]["content"])
print("\nTokens used:", data["usage"])

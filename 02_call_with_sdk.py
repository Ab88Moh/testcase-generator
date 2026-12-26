"""Task 3, step 2: the same call with the openai SDK."""
import os

import openai
from dotenv import load_dotenv

# Change these and run again to see what each one does
SYSTEM_PROMPT = "You are aa automotive engineer. Answer briefly."
TEMPERATURE = 0.2  # low = more consistent, high = more varied
MAX_TOKENS = 1000  # upper limit on the length of the answer

REQUIREMENT = (
    "The window regulator shall stop and reverse when an obstacle "
    "is detected while closing (anti-pinch)."
)

load_dotenv()

# The client keeps the URL and key, and builds the headers for us.
# Changing base_url is all it takes to use another provider.
client = openai.OpenAI(
    api_key=os.environ["LLM_API_KEY"],
    base_url=os.environ["LLM_BASE_URL"],
    timeout=30,
    max_retries=1,  # the SDK retries timeouts, 429 and 5xx errors by itself
)


def ask(requirement, system_prompt=SYSTEM_PROMPT, temperature=TEMPERATURE, max_tokens=MAX_TOKENS):
    return client.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Suggest 3 test cases for this requirement: {requirement}"},
        ],
        temperature=temperature,
        max_tokens=max_tokens,
    )


if __name__ == "__main__":
    try:
        response = ask(REQUIREMENT)
    except openai.APIStatusError as error:  # the server answered with 4xx or 5xx
        print("Status code:", error.status_code)
        print("Error:", error.response.text)
        raise SystemExit(1)
    except openai.APIConnectionError as error:  # no answer: timeout or no network
        print("No answer from the server:", error)
        raise SystemExit(1)

    choice = response.choices[0]
    print("Answer:\n" + (choice.message.content or "(empty)"))
    print("\nFinish reason:", choice.finish_reason)  # "stop" = complete, "length" = cut off
    print("Tokens used:", response.usage.total_tokens)

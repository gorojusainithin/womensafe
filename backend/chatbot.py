import os
import openai
from typing import Optional

# Optional .env support (local development). If python-dotenv is installed, it will be used.
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

OPENAI_API_KEY: Optional[str] = os.environ.get("OPENAI_API_KEY")
if OPENAI_API_KEY:
    openai.api_key = OPENAI_API_KEY
else:
    # NOTE: Using a hard-coded API key provided by the user. This is insecure and
    # should only be done temporarily for local testing. Revoke/rotate the key
    # after use and avoid committing it to version control.
    openai.api_key = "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"
    print("Warning: OPENAI_API_KEY not set in environment; using provided hard-coded key.")


def ask_ai(msg: str) -> str:
    """Return an AI response for `msg`. If OpenAI isn't configured or call fails,
    return a friendly fallback instead of raising.
    """
    if not msg:
        return "Please provide a message."

    if not openai.api_key:
        return "AI unavailable: OPENAI_API_KEY not configured."

    try:
        res = openai.ChatCompletion.create(
            model="gpt-4",
            messages=[{"role": "user", "content": msg}],
            timeout=15,
        )
        # Safely extract the assistant content
        if res and getattr(res, "choices", None):
            choice = res.choices[0]
            # Different client versions have different shapes; handle common cases
            content = getattr(choice, "message", {}).get("content") if hasattr(choice, "message") else getattr(choice, "text", None)
            return content or "AI returned no content."
        return "AI returned no content."
    except Exception as e:
        # Keep failure silent and return a fallback message
        print(f"OpenAI request failed: {e}")
        return "AI unavailable: an error occurred while fetching the response."
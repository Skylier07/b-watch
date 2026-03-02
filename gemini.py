"""
Gemini AI client for the enrollment-tool chat.
Answers questions about classes taken, major, and course evaluations
(weight, easiness, clarity, workload, helpfulness).
"""

from google import genai
from google.genai import types

try:
    from config import GEMINI_API_KEY
except ImportError:
    GEMINI_API_KEY = None

# Model for chat; use a stable Gemini model


_client = None


def _get_client():
    """Lazy-initialize and return the Gemini client."""
    global _client
    if _client is None:
        if not GEMINI_API_KEY:
            raise RuntimeError("GEMINI_API_KEY is not set (check config)")
        _client = genai.Client(api_key=GEMINI_API_KEY)
    return _client


def generate_response(
    prompt: str,
    *,
    model: str | None = None,
    system_instruction: str | None = None,
) -> str:
    """
    Generate a text response from Gemini for the given prompt.

    Args:
        prompt: User message or question.
        model: Override model name; defaults to DEFAULT_MODEL.
        system_instruction: Optional system context (e.g. role for enrollment Q&A).

    Returns:
        Generated text. Raises on API/config errors.
    """
    client = _get_client()
    model_name = model or DEFAULT_MODEL

    config = (
        types.GenerateContentConfig(system_instruction=system_instruction)
        if system_instruction
        else None
    )

    response = client.models.generate_content(
        model=model_name,
        contents=prompt,
        config=config,
    )

    if not response.text:
        return ""
    return response.text.strip()


# Optional: enrollment-specific system prompt for consistent Q&A
ENROLLMENT_SYSTEM_PROMPT = """You are a helpful assistant for a class enrollment and planning tool.
You answer questions about:
- What requirements they need satisfied.
- Their interest
- Course evaluations: weight (importance), easiness, clarity, workload, helpfulness (Out of 1 to 10); If the user says they don't care about a certain aspect, set the weight to 0. If there is no mentioning of a criteria, give it a 3;
There are 5 types of GEs strictly:
Literary_and_Cultural_Analysis, Philosophical_and_Linguistic_Analysis, Visual_and_Performance_Arts_Analysis_and_Practice, Life_Sciences, Physical_Sciences, Historical_Analysis, Social_Analysis
Keep answers concise and relevant to enrollment and course planning.
Try not to make multiple criterias high scores. The stronger the user expresses the need for a certain criteria, the higher the score.
Words like preferably earns a score of 5-6. 


Return in the format of strictly this dictionary (Easier is higher score, Lower workload is higher score)
{easiness: value, clarity: value, workload: value, helpfulness: value, requirement: requirement_to_satisfy, interest: interest}
"""
# reasoning: reasoning_for_class_choices

def chat_enrollment(user_message: str, *, model: str | None = None) -> str:
    """
    Chat with Gemini in the context of enrollment and course evaluation.

    Use this for: classes taken, major, and evaluation metrics.
    """
    return generate_response(
        user_message,
        model=model,
        system_instruction=ENROLLMENT_SYSTEM_PROMPT,
    )


if __name__ == "__main__":
    # Quick test when run directly
    try:
        out = generate_response("Explain how AI works in a few words.")
        print(out)
    except Exception as e:
        print("Error:", e)

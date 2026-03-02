import json
from google import genai
from google.genai import types

try:
    from config import GEMINI_API_KEY
except ImportError:
    GEMINI_API_KEY = None

DEFAULT_MODEL = "gemini-3-flash-preview"

_client = None


def _get_client():
    """Lazy-initialize and return the Gemini client."""
    global _client
    if _client is None:
        if not GEMINI_API_KEY:
            raise RuntimeError("GEMINI_API_KEY is not set (check config)")
        _client = genai.Client(api_key=GEMINI_API_KEY)
    return _client


RECOMMENDER_SYSTEM_PROMPT = """You are an expert academic advisor for a class enrollment tool.
Your task is to review a student's interests and a provided list of available classes.
Based on this information, select exactly the 10 best classes that align with what the student wants to learn.

Please return your answer strictly in a JSON array, where each item is:

- "course_name": ONLY the code of the course. (e.g. CS 32, Arabic 1C)
"""


def gemini_decision(
    interests: str,
    available_classes: list[str],
    *,
    model: str | None = None,
) -> str:
    """
    Generate a top-10 list of recommended classes from Gemini.

    Args:
        interests: A string describing the user's academic or personal interests.
        available_classes: A list of strings representing the catalog of available courses.
        model: Override model name; defaults to DEFAULT_MODEL.

    Returns:
        A JSON-formatted string containing the top 10 recommended classes.
    """
    client = _get_client()
    model_name = model or DEFAULT_MODEL


    prompt = f"Student Interests: {interests}\n\nAvailable Classes:\n"
    for course in available_classes:
        prompt += f"- {course}\n"

    config = types.GenerateContentConfig(
        system_instruction=RECOMMENDER_SYSTEM_PROMPT,
        response_mime_type="application/json",
        temperature=0.2, 
    )

    response = client.models.generate_content(
        model=model_name,
        contents=prompt,
        config=config,
    )

    if not response.text:
        return "[]"
    return response.text.strip()


REASONING_SYSTEM_PROMPT = """You are an expert academic advisor. Given a student's interests, their criteria (easiness, clarity, workload, helpfulness), and a list of class choices, write exactly 2 sentences explaining why these classes are good choices for them. Be concise and specific."""


def gemini_reasoning(
    interest: str,
    criteria: dict[str, str | float],
    class_choices: list[str],
    *,
    model: str | None = None,
) -> str:
    """
    Ask Gemini why the given class choices are good for the student.

    Args:
        interest: A string describing the student's academic or personal interests.
        criteria: A dict with keys 'easiness', 'clarity', 'workload', 'helpfulness'
            (values are typically ratings or preferences).
        class_choices: List of course names/codes that were chosen.
        model: Override model name; defaults to DEFAULT_MODEL.

    Returns:
        A 2-sentence string explaining why these classes are good choices.
    """
    client = _get_client()
    model_name = model or DEFAULT_MODEL

    criteria_str = ", ".join(f"{k}: {v}" for k, v in criteria.items())
    classes_str = ", ".join(class_choices)

    prompt = f"""Student interest: {interest}

Criteria (preferences/ratings): {criteria_str}

Class choices: {classes_str}

Write exactly 2 sentences on why these are good class choices for this student."""

    config = types.GenerateContentConfig(
        system_instruction=REASONING_SYSTEM_PROMPT,
        temperature=0.3,
    )

    response = client.models.generate_content(
        model=model_name,
        contents=prompt,
        config=config,
    )

    if not response.text:
        return ""
    return response.text.strip()


if __name__ == "__main__":
    # test
    sample_interests = "I love artificial intelligence, learning how the human brain works, and I need to fulfill a physical science GE."
    
    # Mock database of available classes
    sample_catalog = [
        "CS 188: Artificial Intelligence",
        "ENG 101: Intro to Literature",
        "NEURO 101: Brain and Behavior",
        "PHYSICS 10: Physics for Future Presidents",
        "PSYCH 110: Cognitive Psychology",
        "ART 10: Art History",
        "CS 189: Machine Learning",
        "BIO 1A: General Biology",
        "ASTRO 1: Introduction to Astronomy",
        "PHIL 2: Ethics in Technology",
        "MATH 54: Linear Algebra",
        "HIST 133: History of Science"
    ]

    try:
        json_output = recommend_classes(sample_interests, sample_catalog)
        
        # Parse the JSON string back into a Python list to prove it works
        parsed_recommendations = json.loads(json_output)
        
        print(parsed_recommendations)
    except Exception as e:
        print("Error:", e)
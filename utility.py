import re
from typing import Any


def extract_reply(text: str) -> dict[str, Any]:
    """
    Extract fields from a string in the format:
    {easiness: value, clarity: value, workload: value, helpfulness: value,
     reasoning: reasoning_for_class_choices, classes_id: array_of_class_ids}

    Returns a dict with keys: easiness, clarity, workload, helpfulness, reasoning, classes_id.
    """
    text = text.strip()

    # Extract numeric fields (easiness, clarity, workload, helpfulness)
    easiness = _extract_numeric_field(text, "easiness")
    clarity = _extract_numeric_field(text, "clarity")
    workload = _extract_numeric_field(text, "workload")
    helpfulness = _extract_numeric_field(text, "helpfulness")

    # Extract reasoning (text between "reasoning:" and ", classes_id:")
    reasoning_match = re.search(
        r"reasoning\s*:\s*(.+?)\s*,\s*classes_id\s*:",
        text,
        re.DOTALL | re.IGNORECASE,
    )
    reasoning = reasoning_match.group(1).strip() if reasoning_match else ""

    # Extract classes_id array
    classes_id = _extract_classes_id(text)

    return {
        "easiness": easiness,
        "clarity": clarity,
        "workload": workload,
        "helpfulness": helpfulness,
        "reasoning": reasoning,
        "classes_id": classes_id,
    }


def _extract_numeric_field(text: str, field_name: str) -> int | float | None:
    """Extract a numeric value for a given field name."""
    pattern = rf"{re.escape(field_name)}\s*:\s*([0-9]+(?:\.[0-9]+)?)"
    match = re.search(pattern, text, re.IGNORECASE)
    if match:
        val = match.group(1)
        return float(val) if "." in val else int(val)
    return None


def _extract_classes_id(text: str) -> list[Any]:
    """Extract classes_id array - supports [1, 2, 3] or [id1, id2] style."""
    # Match classes_id: [...] with possible whitespace
    match = re.search(r"classes_id\s*:\s*\[(.*?)\]", text, re.DOTALL)
    if not match:
        return []
    inner = match.group(1).strip()
    if not inner:
        return []
    # Split by comma and convert to int where possible
    parts = [p.strip() for p in inner.split(",")]
    result = []
    for p in parts:
        if p.isdigit():
            result.append(int(p))
        else:
            # Keep as string if not a plain number (e.g. quoted or other id format)
            result.append(p.strip('"\'') or p)
    return result

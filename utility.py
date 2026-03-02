import json
import re
from typing import Any


def extract_reply(text: str) -> dict[str, Any]:
    """
    Extract fields from a string in the format:
    - JSON: {"easiness": value, "clarity": value, ...}
    - Or unquoted: {easiness: value, clarity: value, ...}

    Returns a dict with keys: easiness, clarity, workload, helpfulness, reasoning, classes_id.
    """
    text = text.strip()

    # Try parsing as JSON first (API often returns valid JSON)
    parsed = _try_parse_json(text)
    if parsed is not None:
        return parsed

    # Fall back to regex for unquoted / plain text format
    easiness = _extract_numeric_field(text, "easiness")
    clarity = _extract_numeric_field(text, "clarity")
    workload = _extract_numeric_field(text, "workload")
    helpfulness = _extract_numeric_field(text, "helpfulness")

    reasoning_match = re.search(
        r"reasoning\s*:\s*(.+?)\s*,\s*classes_id\s*:",
        text,
        re.DOTALL | re.IGNORECASE,
    )
    reasoning = reasoning_match.group(1).strip() if reasoning_match else ""

    classes_id = _extract_classes_id(text)

    return {
        "easiness": easiness,
        "clarity": clarity,
        "workload": workload,
        "helpfulness": helpfulness,
        "reasoning": reasoning,
        "classes_id": classes_id,
    }


def _try_parse_json(text: str) -> dict[str, Any] | None:
    """Parse text as JSON and return normalized dict, or None if not valid JSON."""
    # Allow text that is JSON wrapped in markdown code blocks
    stripped = text.strip()
    if stripped.startswith("```"):
        lines = stripped.split("\n")
        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        stripped = "\n".join(lines)
    try:
        data = json.loads(stripped)
    except (json.JSONDecodeError, TypeError):
        return None
    if not isinstance(data, dict):
        return None
    # Normalize to expected keys and types
    result = {
        "easiness": _norm_number(data.get("easiness")),
        "clarity": _norm_number(data.get("clarity")),
        "workload": _norm_number(data.get("workload")),
        "helpfulness": _norm_number(data.get("helpfulness")),
        "reasoning": _norm_str(data.get("reasoning")),
        "classes_id": _norm_classes_id(data.get("classes_id")),
    }
    return result


def _norm_number(val: Any) -> int | float | None:
    """Coerce value to int or float, or None."""
    if val is None:
        return None
    if isinstance(val, bool):
        return None
    if isinstance(val, int):
        return val
    if isinstance(val, float):
        return int(val) if val == int(val) else val
    try:
        return int(val)
    except (TypeError, ValueError):
        pass
    try:
        return float(val)
    except (TypeError, ValueError):
        return None


def _norm_str(val: Any) -> str:
    """Coerce value to str."""
    if val is None:
        return ""
    return str(val).strip()


def _norm_classes_id(val: Any) -> list[Any]:
    """Coerce value to list of class ids (strings or ints)."""
    if val is None:
        return []
    if not isinstance(val, list):
        return []
    out = []
    for item in val:
        if isinstance(item, (int, float)):
            out.append(int(item) if item == int(item) else item)
        else:
            out.append(str(item).strip())
    return out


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


def criteria_weight_conversion(easiness, clarity, workload, helpfulness):
    while((clarity + easiness + workload+ helpfulness) >= 24):
        clarity-=0.25
        easiness-=0.25
        workload-=0.25
        helpfulness-=0.25
    
    bruinwalk_equiv = {
        "easiness": easiness/2, 
        "clarity": clarity/2, 
        "workload": workload/2, 
        "helpfulness": helpfulness/2
    }
    return bruinwalk_equiv

def get_bruinwalk(class_id: str, prof_name: str) -> dict[str, float]: 
    """
    PLEASE REMOVE THEM.
    """
    bruinwalk = {
        "easiness": 7/2, 
        "clarity": 5/2, 
        "workload": 6/2, 
        "helpfulness": 0/2
    }
    return bruinwalk


def top_20_reqs(
    criteria: dict[str, float],
    classes: list[dict[str, str]], # Updated to a list of dictionaries (objects)
) -> list[dict[str, str | float]]:
    """
    Loop through all classes and return the top 20 that best meet the user's
    criteria. Higher is better for easiness, clarity, helpfulness; lower is 
    better for workload.
    """
    min_easiness = criteria.get("easiness", 0)
    min_clarity = criteria.get("clarity", 0)
    min_helpfulness = criteria.get("helpfulness", 0)
    max_workload = criteria.get("workload", 5.0) 

    scored = []
    
    # Iterate directly through the list of class objects
    for class_info in classes:
        # Extract the necessary fields from the object safely
        class_id = class_info.get("class_id", "")
        prof_name = class_info.get("professor", "")
        
        # Skip if somehow there is no class_id
        if not class_id:
            continue
            
        real = get_bruinwalk(class_id, prof_name) 
        
        ease = real.get("easiness") or 0
        clarity = real.get("clarity") or 0
        workload = real.get("workload") or 0
        helpful = real.get("helpfulness") or 0
        
        if (
            ease >= min_easiness
            and clarity >= min_clarity
            and helpful >= min_helpfulness
            and workload <= max_workload
        ):
            score = (
                (ease - min_easiness)
                + (clarity - min_clarity)
                + (helpful - min_helpfulness)
                + (max_workload - workload)
            )
            
            scored.append((score, class_id, prof_name, ease, clarity, workload, helpful))

    scored.sort(key=lambda x: x[0], reverse=True)
    
    result: list[dict[str, str | float]] = []
    
    for item in scored[:20]:
        score, c_id, prof, e, c, w, h = item
        result.append({
            "class_id": c_id,
            "professor": prof,
            "easiness": e,
            "clarity": c,
            "workload": w,
            "helpfulness": h,
        })
        
    return result


if __name__ == "__main__":
    # Short test for top_20_reqs
    criteria_list = [{"easiness": 2, "clarity": 2, "workload": 5, "helpfulness": 0}]
    classes = {
        f"CLASS{i}": {"name": f"Class {i}", "professor_name": f"Prof {i}"}
        for i in range(25)
    }
    result = top_20_reqs(criteria_list, classes)
    assert len(result) <= 20, "should return at most 20 classes"
    assert all(r["class_id"] in classes for r in result), "all returned classes should be from input"
    assert all("professor" in r and "easiness" in r for r in result), "each result should have professor and easiness"
    print(f"top_20_reqs passed: got {len(result)} classes")
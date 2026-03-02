import json
import re
from typing import Any
from blearn import get_bruinwalk
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from config import MONGO_URI

# Connect to MongoDB
MONGO_URI = MONGO_URI
mongo_client = MongoClient(MONGO_URI)

db = mongo_client['class_planner']
class_collection = db['class']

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
    requirement = _extract_string_field(text, "requirement")
    interest = _extract_string_field(text, "interest")
    classes_id = _extract_classes_id(text)

    return {
        "easiness": easiness,
        "clarity": clarity,
        "workload": workload,
        "helpfulness": helpfulness,
        "requirement": requirement,
        "interest": interest,
    }


def _try_parse_json(text: str) -> dict[str, Any] | None:
    """Parse text as JSON and return normalized dict, or None if not valid JSON."""
    stripped = text.strip()

    # Strip markdown code fences
    if stripped.startswith("```"):
        lines = stripped.split("\n")
        if lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        stripped = "\n".join(lines)

    # Try the whole text first
    try:
        data = json.loads(stripped)
    except (json.JSONDecodeError, TypeError):
        data = None

    # If that failed, try to extract the first {...} JSON object from the text
    if data is None:
        match = re.search(r"\{[^{}]*\}", stripped, re.DOTALL)
        if match:
            try:
                data = json.loads(match.group(0))
            except (json.JSONDecodeError, TypeError):
                data = None

    if data is None:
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
        "requirement": _norm_str(data.get("requirement")),
        "interest": _norm_str(data.get("interest")),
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


def _extract_string_field(text: str, field_name: str) -> str | None:
    """Extract a quoted string value for a given field name (e.g. requirement: \"Life Science GE\")."""
    pattern = rf"{re.escape(field_name)}\s*:\s*[\"']([^\"']*)[\"']"
    match = re.search(pattern, text, re.IGNORECASE)
    if match:
        return match.group(1).strip() or None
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


def criteria_weight_conversion(ratings):
    """
    Takes an object with easiness, clarity, workload, helpfulness.
    Returns an object in the same format with values normalized (if sum >= 24) and scaled to Bruinwalk equiv.
    """
    easiness = float(ratings.get("easiness", 0))
    clarity = float(ratings.get("clarity", 0))
    workload = float(ratings.get("workload", 0))
    helpfulness = float(ratings.get("helpfulness", 0))

    while (clarity + easiness + workload + helpfulness) >= 24:
        clarity -= 0.25
        easiness -= 0.25
        workload -= 0.25
        helpfulness -= 0.25
        
    return {
        "easiness": (easiness / 2)-1,
        "clarity": (clarity / 2)-1,
        "workload": (workload / 2)-1,
        "helpfulness": (helpfulness / 2)-1,
    }

def get_detailed_class_objects(class_names, class_collection):
    """
    Takes a list of class names and returns an array of dictionaries 
    containing the class name, professor, and Bruinwalk ratings.
    """
    detailed_classes = []
    
    # Query the collection for all matching classes
    cursor = class_collection.find({'full_class_name': {'$in': class_names}})
    
    for class_data in cursor:
        current_class_name = class_data.get('full_class_name', class_data.get('class_id', 'Unknown Class'))
        
        # Grab professor name (Adjust the key 'professor' if it is named differently in your DB)
        professor_name = class_data.get('professor', 'Unknown Professor')
        
        bw_ratings = class_data.get('bruinwalk_rating', {})
        
        # Default ratings to 0 if the 'bruinwalk_rating' object is missing
        if not bw_ratings:
            actual_clarity = 0.0
            actual_easiness = 0.0
            actual_helpfulness = 0.0
            actual_workload = 0.0
        else:
            try:
                # Extract actual values using your fallback logic for helpfulness
                actual_clarity = float(bw_ratings.get('clarity', 0))
                actual_easiness = float(bw_ratings.get('easiness', 0))
                actual_helpfulness = float(bw_ratings.get('helpfullness', bw_ratings.get('helpfulness', 0)))
                actual_workload = float(bw_ratings.get('workload', 0))
            except (ValueError, TypeError):
                print(f"Rating data format error for {current_class_name}. Defaulting to 0s.")
                actual_clarity = actual_easiness = actual_helpfulness = actual_workload = 0.0
        
        # Construct the requested object format
        class_obj = {
            "class_name": current_class_name,
            "professor": professor_name,
            "clarity": actual_clarity,
            "easiness": actual_easiness,
            "helpfulness": actual_helpfulness,
            "workload": actual_workload
        }
        
        detailed_classes.append(class_obj)
        
    return detailed_classes

# ==========================================
# Example usage based on your context:
# ==========================================
# classes = ["CS 31", "MATH 32A"] # Example input
# classes_for_template = get_detailed_class_objects(classes, class_collection)
# print(classes_for_template)

def get_detailed_class_objects(class_names, class_collection):
    """
    Takes a list of class names and returns an array of dictionaries 
    containing the class name, professor, and Bruinwalk ratings.
    """
    detailed_classes = []
    
    # Query the collection for all matching classes
    cursor = class_collection.find({'full_class_name': {'$in': class_names}})
    
    for class_data in cursor:
        current_class_name = class_data.get('full_class_name', class_data.get('class_id', 'Unknown Class'))
        
        # Grab professor name (Adjust the key 'professor' if it is named differently in your DB)
        professor_name = class_data.get('instructor', 'Unknown Professor')
        
        bw_ratings = class_data.get('bruinwalk_rating', {})
        
        # Default ratings to 0 if the 'bruinwalk_rating' object is missing
        if not bw_ratings:
            actual_clarity = 0.0
            actual_easiness = 0.0
            actual_helpfulness = 0.0
            actual_workload = 0.0
        else:
            try:
                # Extract actual values using your fallback logic for helpfulness
                actual_clarity = float(bw_ratings.get('clarity', 0))
                actual_easiness = float(bw_ratings.get('easiness', 0))
                actual_helpfulness = float(bw_ratings.get('helpfullness', bw_ratings.get('helpfulness', 0)))
                actual_workload = float(bw_ratings.get('workload', 0))
            except (ValueError, TypeError):
                print(f"Rating data format error for {current_class_name}. Defaulting to 0s.")
                actual_clarity = actual_easiness = actual_helpfulness = actual_workload = 0.0
        
        # Construct the requested object format
        class_obj = {
            "class_name": current_class_name,
            "professor": professor_name,
            "clarity": actual_clarity,
            "easiness": actual_easiness,
            "helpfulness": actual_helpfulness,
            "workload": actual_workload
        }
        
        detailed_classes.append(class_obj)
        
    return detailed_classes

# ==========================================
# Example usage based on your context:
# ==========================================
# classes = ["CS 31", "MATH 32A"] # Example input
# classes_for_template = get_detailed_class_objects(classes, class_collection)
# print(classes_for_template)

def filter_classes_by_rating(full_class_names, target_ratings):
    """
    Takes a list of class names and a dictionary of target Bruinwalk ratings.
    Returns a list of class names that meet or exceed the target criteria.
    """
    approved_classes = []
    converted_ratings = criteria_weight_conversion(target_ratings)
    # CORRECTED: Querying the 'full_class_name' field instead of 'class_id'
    cursor = class_collection.find({'full_class_name': {'$in': full_class_names}})
    
    for class_data in cursor:
        bw_ratings = class_data.get('bruinwalk_rating')
        # Grab the full_class_name for our print statements and final list
        current_class_name = class_data.get('full_class_name', class_data.get('class_id'))
        avail = class_data.get("avail")
        # REMOVED CUZ SPRING
        # if(avail<=0):
        #     continue

        if not bw_ratings:
            print(f"Skipping {current_class_name}: No Bruinwalk ratings found.")
            continue
            
        try:
            # Extract actual values from your database
            actual_easiness = float(bw_ratings.get('easiness', 0))
            actual_clarity = float(bw_ratings.get('clarity', 0))
            actual_workload = float(bw_ratings.get('workload', 0)) 
            actual_helpfulness = float(bw_ratings.get('helpfullness', bw_ratings.get('helpfulness', 0)))

            # Extract target values (use converted Bruinwalk-scale ratings)
            t_easiness = float(converted_ratings.get('easiness', 0))
            t_clarity = float(converted_ratings.get('clarity', 0))
            t_workload = float(converted_ratings.get('workload', 0))
            t_helpfulness = float(converted_ratings.get('helpfulness', 0))

            # Evaluate criteria (Good traits >= target, Workload <= target)
            if (actual_easiness >= t_easiness and 
                actual_clarity >= t_clarity and 
                actual_workload >= t_workload and 
                actual_helpfulness >= t_helpfulness):
                
                # CORRECTED: Appending the full_class_name
                approved_classes.append(current_class_name)
                print("Adding apporved class")
            else:
                print(f"Class {current_class_name} failed to meet the criteria.")
                
        except (ValueError, TypeError):
            print(f"Skipping {current_class_name}: Rating data format error.")
            continue
            
    return approved_classes


def top_reqs(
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
    max_workload = criteria.get("workload", 0) 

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
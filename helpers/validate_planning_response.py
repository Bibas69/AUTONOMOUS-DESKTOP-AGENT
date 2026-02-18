import json
import re
from typing import Dict, Any

# --------------------------------------------------
# Allowed executor tools (single source of truth)
# --------------------------------------------------
ALLOWED_TOOLS = {
    "Web Search",
    "Web Scraper",
    "File Read",
    "File Write",
    "File Append",
    "Document Generator",
    "Weather API",
    "Google Drive API",
    "Google Sheets API",
    "Google Calendar API",
    "Whatsapp API",
    "Meta Business Chats",
    "Send Emails",
}

# --------------------------------------------------
# JSON extraction (safe)
# --------------------------------------------------
def extract_json_object(text: str) -> Dict[str, Any]:
    text = text.strip()

    # Try direct JSON
    try:
        parsed = json.loads(text)
        if isinstance(parsed, dict):
            return parsed
        raise ValueError("Top-level JSON must be an object")
    except json.JSONDecodeError:
        pass

    # Fallback: markdown code block
    match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text)
    if match:
        try:
            parsed = json.loads(match.group(1).strip())
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            pass

    raise ValueError("No valid JSON object found")

# --------------------------------------------------
# Planner response validation
# --------------------------------------------------
def validate_planning_response(raw_output: str) -> Dict[str, Any]:
    try:
        data = extract_json_object(raw_output)
    except ValueError as e:
        return {
            "valid": False,
            "error": str(e),
        }

    # Required top-level keys
    if set(data.keys()) != {"plan_description", "steps"}:
        return {
            "valid": False,
            "error": "Response must contain only 'plan_description' and 'steps'",
        }

    # Validate plan_description
    if not isinstance(data["plan_description"], str):
        return {
            "valid": False,
            "error": "plan_description must be a string",
        }

    # Validate steps
    steps = data["steps"]
    if not isinstance(steps, list):
        return {
            "valid": False,
            "error": "steps must be a list",
        }

    for i, step in enumerate(steps):
        if not isinstance(step, dict):
            return {
                "valid": False,
                "error": f"Step {i} must be an object",
            }

        required_keys = {"action", "tool", "input", "expected_output"}
        if set(step.keys()) != required_keys:
            return {
                "valid": False,
                "error": f"Step {i} must contain exactly {required_keys}",
            }

        # action
        if not isinstance(step["action"], str) or not step["action"].strip():
            return {
                "valid": False,
                "error": f"Step {i}: action must be a non-empty string",
            }

        # tool (CRITICAL)
        tool = step["tool"]
        if tool is not None:
            if not isinstance(tool, str):
                return {
                    "valid": False,
                    "error": f"Step {i}: tool must be a string or null",
                }

            if tool not in ALLOWED_TOOLS:
                return {
                    "valid": False,
                    "error": f"Step {i}: unsupported tool '{tool}'",
                }

        # input
        if step["input"] is not None and not isinstance(step["input"], (str, dict)):
            return {
                "valid": False,
                "error": f"Step {i}: input must be string, dict, or null",
            }

        # expected_output
        if not isinstance(step["expected_output"], str):
            return {
                "valid": False,
                "error": f"Step {i}: expected_output must be a string",
            }

    return {
        "valid": True,
        "plan": data,
    }

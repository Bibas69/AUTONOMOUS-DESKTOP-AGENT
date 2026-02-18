import json
import re

"""
Extracts a single JSON object from LLM output.
Rejects array and malformed structures.
"""
def extract_json_object(text:str) -> dict:
    text = text.strip()
    try:
        parsed = json.loads(text)
        if isinstance(parsed, dict):
            return parsed
        raise ValueError("Top-level JSON must be an object")
    except json.JSONDecodeError:
        pass

    #Fallback: extract from markdown code block.
    match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", text)
    if match:
        try:
            parsed = json.loads(match.group(1).strip())
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            pass

    raise ValueError("No valid JSON object found")

"""
Validate the supervisor decision.
"""
ALLOWED_DECISIONS = ["create_plan", "execute_plan", "retry_execution", "replan", "terminate_success", "terminate_failure"]

def validate_supervisor_decision(raw_output: str) -> dict:
    try:
        data = extract_json_object(raw_output)
    except ValueError as e:
        return {
            "decision": "terminate_failure",
            "reason": str(e)
        }
    decision = data.get("decision", "")
    if decision not in ALLOWED_DECISIONS:
        return{
            "decision": "terminate_failure",
            "reason": f"Invalid decision: {decision}."
        }

    reason = data.get("reason")
    if reason is not None and not isinstance(reason, str):
        return {
            "decision": "terminate_failure",
            "reason": "Reason must be a string or null."
        }

    if set(data.keys()) - {"decision", "reason"}:
        return {
            "decision": "terminate_failure",
            "reason": "Unexpected key in response."
        }
    return {
        "decision": decision,
        "reason": reason
    }
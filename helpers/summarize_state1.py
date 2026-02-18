from typing import Dict, List, Any, Optional
from states import AgentState

# ------------------ helpers ------------------

def dict_to_string(d: Optional[Dict[str, Any]]) -> str:
    if not d:
        return "NONE"
    return ", ".join(f"{k}={v}" for k, v in d.items())


def safe_str(value: Any) -> str:
    if value is None:
        return "NONE"
    if isinstance(value, str) and value.strip() == "":
        return "NONE"
    return str(value)


# ------------------ task ------------------

def summarize_task(state: AgentState) -> str:
    return f"TASK: {safe_str(state.get('task'))}"


# ------------------ plan ------------------

def summarize_plan_steps(plan: Dict[str, Any]) -> str:
    plan_steps = plan.get("plan_steps") or []

    if not plan_steps:
        return "PLAN STEPS: NONE"

    lines: List[str] = []
    for step in plan_steps:
        lines.append(f"STEP ID: {safe_str(step.get('step_id'))}")
        lines.append(f"STEP NO: {safe_str(step.get('step_no'))}")
        lines.append(f"STEP DESCRIPTION: {safe_str(step.get('step_description'))}")
        lines.append("-" * 30)

    return "\n".join(lines)


def summarize_plan(state: AgentState) -> str:
    plans = state.get("plan") or []

    if not plans:
        return "PLAN: NONE"

    latest_plan = plans[-1]

    lines = [
        f"PLAN ID: {safe_str(latest_plan.get('plan_id'))}",
        f"PLAN NO: {safe_str(latest_plan.get('plan_no'))}",
        f"PLAN DESCRIPTION: {safe_str(latest_plan.get('plan_description'))}",
        summarize_plan_steps(latest_plan),
        f"PLAN STATUS: {safe_str(latest_plan.get('plan_status'))}",
    ]

    return "\n".join(lines)


# ------------------ tools ------------------

def summarize_used_tools(tools_used: Optional[List[Dict[str, Any]]]) -> str:
    tools_used = tools_used or []

    if not tools_used:
        return "TOOLS USED: NONE"

    lines: List[str] = []
    for tool in tools_used:
        lines.append(f"TOOL ID: {safe_str(tool.get('tool_id'))}")
        lines.append(f"TOOL NAME: {safe_str(tool.get('tool_name'))}")
        lines.append(f"INPUT: {dict_to_string(tool.get('_input_'))}")
        lines.append(f"OUTPUT: {dict_to_string(tool.get('_output_'))}")
        lines.append("-" * 30)

    return "\n".join(lines)


# ------------------ execution ------------------

def summarize_executed_steps(execution: Dict[str, Any]) -> str:
    executed_steps = execution.get("executed_steps") or []

    if not executed_steps:
        return "EXECUTED STEPS: NONE"

    lines: List[str] = []
    for step in executed_steps:
        lines.append(f"STEP ID: {safe_str(step.get('step_id'))}")
        lines.append(f"STEP NO: {safe_str(step.get('step_no'))}")
        lines.append(f"STEP DESCRIPTION: {safe_str(step.get('step_description'))}")
        lines.append(summarize_used_tools(step.get("tools_used")))
        lines.append(f"STEP STATUS: {safe_str(step.get('step_status'))}")
        lines.append(f"STEP RESULT: {safe_str(step.get('result'))}")
        lines.append("=" * 40)

    return "\n".join(lines)


def summarize_execution(state: AgentState) -> str:
    executions = state.get("execution") or []

    if not executions:
        return "EXECUTION: NONE"

    latest_execution = executions[-1]

    lines = [
        f"EXECUTION ID: {safe_str(latest_execution.get('execution_id'))}",
        summarize_executed_steps(latest_execution),
    ]

    return "\n".join(lines)


# ------------------ full state ------------------

def summarize_state(state: AgentState) -> str:
    sections = [
        summarize_task(state),
        summarize_plan(state),
        summarize_execution(state),
        f"ERROR: {safe_str(state.get('error'))}",
        f"FINAL RESULT: {safe_str(state.get('final_result'))}",
    ]

    return "\n\n".join(sections)


# ------------------- tests ------------------------

def test_empty_state():
    state: AgentState = {}
    print(summarize_state(state))


def test_plan_only():
    state: AgentState = {
        "task": "Build an API",
        "plan": [
            {
                "plan_id": "p1",
                "plan_no": 1,
                "plan_description": "API development plan",
                "plan_status": "PENDING",
                "plan_steps": [
                    {
                        "step_id": "s1",
                        "step_no": 1,
                        "step_description": "Design schema",
                    }
                ],
            }
        ],
        "execution": [],
    }
    print(summarize_state(state))


def test_full_execution():
    state: AgentState = {
        "task": "Build an API",
        "plan": [],
        "execution": [
            {
                "execution_id": "e1",
                "executed_steps": [
                    {
                        "step_id": "s1",
                        "step_no": 1,
                        "step_description": "Call DB tool",
                        "tools_used": [
                            {
                                "tool_id": "t1",
                                "tool_name": "MongoQuery",
                                "_input_": {"query": "find users"},
                                "_output_": {"count": 10},
                            }
                        ],
                        "step_status": "SUCCESS",
                        "result": "Fetched users",
                    }
                ],
            }
        ],
        "final_result": "API ready",
    }
    print(summarize_state(state))


if __name__ == "__main__":
    test_empty_state()
    test_plan_only()
    test_full_execution()

from typing import Dict, List, Any, Optional
from states import AgentState

# Helper Functions used for this file...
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

# Function to summarize task...
def summarize_task(state: AgentState) -> str:
    return f"TASK: {safe_str(state.get('task'))}"

#Function to summarize plan steps...
def summarize_plan_steps(plan: Dict[str, Any]) -> str:
    plan_steps = plan.get("plan_steps", [])

    if not plan_steps:
        return "PLAN STEPS: NONE"

    lines: List[str] = []

    for step in plan_steps:
        lines.append(f"STEP ID: {safe_str(step.get('step_id'))}")
        lines.append(f"STEP NO: {safe_str(step.get('step_no'))}")
        lines.append(f"STEP DESCRIPTION: {safe_str(step.get('step_description'))}")

        tools_hint = step.get("tools_hint") or []
        if tools_hint:
            lines.append("TOOLS HINTS:")
            for hint in tools_hint:
                lines.append(
                    f"- {safe_str(hint.get('tool_name'))}"
                    + (
                        f" | reason: {safe_str(hint.get('reason'))}"
                        if hint.get("reason")
                        else ""
                    )
                )
        else:
            lines.append("TOOLS HINTS: NONE")

        lines.append("-" * 30)

    return "\n".join(lines)

#Function to summarize the entire plan...
def summarize_plan(state: AgentState) -> str:
    created_plans = state.get("created_plans", [])

    if not created_plans:
        return "PLAN: NONE"

    latest_plan = created_plans[-1]

    lines = [
        f"PLAN ID: {safe_str(latest_plan.get('plan_id'))}",
        f"PLAN NO: {safe_str(latest_plan.get('plan_no'))}",
        f"PLAN DESCRIPTION: {safe_str(latest_plan.get('plan_description'))}",
        "",
        "PLANNED STEPS:",
        summarize_plan_steps(latest_plan),
        "",
        f"PLAN STATUS: {safe_str(latest_plan.get('plan_status'))}",
        f"STARTED AT: {safe_str(latest_plan.get('started_at'))}",
        f"ENDED AT: {safe_str(latest_plan.get('ended_at'))}",
    ]

    return "\n".join(lines)

#Function to summarize the tools used for execution...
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

# Function to summarize the executed steps...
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

#Function to summarize the entire execution process...
def summarize_execution(state: AgentState) -> str:
    executions = state.get("execution", [])

    if not executions:
        return "EXECUTION: NONE"

    latest_execution = executions[-1]

    lines = [
        f"EXECUTION ID: {safe_str(latest_execution.get('execution_id'))}",
        f"PLAN ID: {safe_str(latest_execution.get('plan_id'))}",
        summarize_executed_steps(latest_execution),
    ]

    return "\n".join(lines)

#Function to summarize plan error...
def summarize_plan_error(plan_error: Dict[str, Any]) -> str:
    return (
        f"ERROR ID: {safe_str(plan_error.get('error_id'))}\n"
        f"ERROR NO: {safe_str(plan_error.get('error_no'))}\n"
        f"ERROR CAUSING PLAN ID: {safe_str(plan_error.get('plan_id'))}\n"
        f"DESCRIPTION: {safe_str(plan_error.get('error_description'))}\n"
        f"NEXT STEP: {safe_str(plan_error.get('next_step'))}\n"
        f"OCCURRED AT: {safe_str(plan_error.get('occurred_at'))}"
    )

#Function to summarize execution error...
def summarize_execution_error(exec_error: Dict[str, Any]) -> str:
    failed_step = exec_error.get("failed_step") or {}

    return (
        f"ERROR ID: {safe_str(exec_error.get('error_id'))}\n"
        f"ERROR NO: {safe_str(exec_error.get('error_no'))}\n"
        f"ERROR CAUSING EXECUTION ID: {safe_str(exec_error.get('execution_id'))}\n"
        f"ERROR DESCRIPTION: {safe_str(exec_error.get('error_description'))}\n"
        f"FAILED STEP ID: {safe_str(failed_step.get('step_id'))}\n"
        f"FAILED STEP DESC: {safe_str(failed_step.get('step_description'))}\n"
        f"RETRYABLE: {safe_str(exec_error.get('retryable'))}\n"
        f"OCCURRED AT: {safe_str(exec_error.get('occurred_at'))}"
    )

#Function to summarize the entire error (state level error)...
def summarize_errors(state: AgentState) -> str:
    errors = state.get("error") or []

    if not errors:
        return "ERROR: NONE"

    latest_error = errors[-1]

    plan_errors = latest_error.get("plan_error") or []
    execution_errors = latest_error.get("execution_error") or []

    lines: List[str] = []

    # ---- plan errors ----
    if not plan_errors:
        lines.append("PLAN ERROR: NONE")
    else:
        lines.append("PLAN ERRORS:")
        for pe in plan_errors:
            lines.append(summarize_plan_error(pe))
            lines.append("-" * 40)

    # ---- execution errors ----
    if not execution_errors:
        lines.append("EXECUTION ERROR: NONE")
    else:
        lines.append("EXECUTION ERRORS:")
        for ee in execution_errors:
            lines.append(summarize_execution_error(ee))
            lines.append("-" * 40)

    return "\n".join(lines)

#Function to summarize the entire state...
def summarize_state(state: AgentState) -> str:
    sections = [
        summarize_task(state),
        summarize_plan(state),
        summarize_execution(state),
        summarize_errors(state),
        f"FINAL RESULT: {safe_str(state.get('final_result'))}",
    ]

    return "\n\n".join(sections)

# ------------------- tests ------------------------

def test_empty_state():
    state: AgentState = {
        "messages": [],
    }
    print(summarize_state(state))


def test_plan_only():
    state: AgentState = {
        "messages": [],
        "task": "Build an API",
        "plan": [
            {
                "messages": [],
                "plan_id": "p1",
                "plan_no": 1,
                "plan_description": "API development plan",
                "plan_status": "created",
                "plan_steps": [
                    {
                        "step_id": "s1",
                        "step_no": 1,
                        "step_description": "Design schema",
                        "tools_hint": None,
                    }
                ],
                "started_at": None,
                "ended_at": None,
            }
        ],
        "execution": [],
    }
    print(summarize_state(state))


def test_full_execution():
    state: AgentState = {
        "messages": [],
        "task": "Build an API",
        "plan": [],
        "execution": [
            {
                "execution_id": "e1",
                "plan_id": "p1",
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
                        "step_status": "failed",
                        "result": None,
                        "started_at": None,
                        "ended_at": None,
                    }
                ],
                "started_at": None,
                "ended_at": None,
            }
        ],
        "error": [
            {
                "plan_error": [],
                "execution_error": [
                    {
                        "error_id": "exec_err_1",
                        "error_no": 1,
                        "execution_id": "e1",
                        "error_description": "Database connection timeout",
                        "failed_step": {
                            "step_id": "s1",
                            "step_no": 1,
                            "step_description": "Call DB tool",
                            "tools_hint": None,
                        },
                        "retryable": True,
                        "occurred_at": None,
                    }
                ],
            }
        ],
        "final_result": "API failed due to DB timeout",
    }

    print(summarize_state(state))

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
                        "step_status": "failed",
                        "result": None,
                    }
                ],
            }
        ],
        "error": [
            {
                "plan_error": [],
                "execution_error": [
                    {
                        "error_id": "exec_err_1",
                        "error_no": 1,
                        "execution_id": "e1",
                        "error_description": "Database connection timeout",
                        "failed_step": {
                            "step_id": "s1",
                            "step_no": 1,
                            "step_description": "Call DB tool",
                        },
                        "retryable": True,
                        "occurred_at": None,
                    }
                ],
            }
        ],
        "final_result": "API failed due to DB timeout",
    }

    print(summarize_state(state))


if __name__ == "__main__":
    # test_empty_state()
    # test_plan_only()
    test_full_execution()

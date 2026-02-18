from __future__ import annotations
from typing import TypedDict, Annotated, Dict, Any, Literal, List, Optional
from datetime import datetime

from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage

# ============================================================
# AGENT STATE
# ------------------------------------------------------------
# Shared state for planner–executor–supervisor workflows.
# All agents communicate exclusively via this structure.
# ============================================================

class AgentState(TypedDict):
    #Global, single source of truth for the entire workflow.
    messages: Annotated[List[BaseMessage], add_messages]
    task: Optional[str]
    next_step: Decision
    plan: Optional[Plan]
    execution: Optional[List[Execution]]
    final_result: Optional[str]
    error: Optional[List[Error]]

# ============================================================
# DECISION STATE
# ============================================================

class Decision(TypedDict):
    decision: Literal[
        "create_plan",        # No plan exists yet
        "execute_plan",       # Plan exists, execution should start/continue
        "retry_execution",    # Retry same plan after retryable execution error
        "replan",             # Create a new plan due to plan flaw
        "terminate_success",  # Task completed successfully
        "terminate_failure",  # Task cannot be completed
    ]
    reason: Optional[str]

# ============================================================
# PLANNING STATE
# ============================================================

class Plan(TypedDict):
    #Collection of plans created till now with a single source of memory for the planning agent.
    messages: Annotated[Optional[List[BaseMessage]], add_messages]
    created_plans: List[CreatedPlan]


class CreatedPlan(TypedDict):
    #One complete planning attempt.
    plan_id: str
    plan_no: int
    plan_description: str
    plan_steps: List[Steps]
    plan_status: Literal["created", "in_progress", "completed", "failed"]
    started_at: Optional[datetime]
    ended_at: Optional[datetime]


class Steps(TypedDict):
    #Atomic unit of intent produced by the planner.
    step_id: str
    step_no: int
    step_description: str
    tools_hint: Optional[List[ToolHint]]


class ToolHint(TypedDict):
    #Non-binding planner guidance for tool usage.
    tool_name: str
    reason: Optional[str]


# ============================================================
# EXECUTION STATE
# ============================================================

class Execution(TypedDict):
    #Runtime execution of a plan.
    execution_id: str
    plan_id: str
    executed_steps: List[ExecutedStep]
    started_at: Optional[datetime]
    ended_at: Optional[datetime]


class ExecutedStep(TypedDict):
    #Observed execution record for a step.
    step_id: str
    step_no: int
    step_description: str
    tools_used: Optional[List[ToolUsage]]
    step_status: Literal["in_progress", "completed", "failed"]
    result: Optional[str]
    started_at: Optional[datetime]
    ended_at: Optional[datetime]


class ToolUsage(TypedDict):
    #Concrete record of a tool invocation.
    tool_id: str
    tool_name: str
    _input_: Optional[Dict[str, Any]]
    _output_: Optional[Dict[str, Any]]


# ============================================================
# ERROR STATE
# ============================================================

class Error(TypedDict):
    #Centralized error registry.
    plan_error: Optional[List[PlanError]]
    execution_error: Optional[List[ExecutionError]]


class PlanError(TypedDict):
    #Errors occurring during planning.
    error_id: str
    error_no: int
    plan_id: str
    error_description: str
    next_step: Literal[
        "needs_new_plan",
        "retry_same_plan",
        "cannot_be_done",
    ]
    occurred_at: Optional[datetime]


class ExecutionError(TypedDict):
    #Errors occurring during execution.
    error_id: str
    error_no: int
    execution_id: str
    error_description: str
    failed_step: Steps
    retryable: bool
    occurred_at: Optional[datetime]

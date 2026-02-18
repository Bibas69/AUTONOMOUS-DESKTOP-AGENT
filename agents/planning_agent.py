from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from config import llm
from states import AgentState
from helpers import summarize_state, summarize_plan, validate_planning_response

def planning_agent(state: AgentState) -> AgentState:
    task = state.get("task")
    if not task:
        return {"messages": [AIMessage(content="No task provided by the user.")]}

    conversation_history = state.get("messages", [])
    plan_history = state.get("plan", [])
    error = state.get("error")

    system_prompt = SystemMessage(content="""
        You are the Planning Agent.

        Your job is to create a clear, ordered execution plan to solve the given task.

        You DO NOT execute steps.
        You DO NOT call tools.
        You ONLY create a plan that will be executed later by an Executor Agent.

        ────────────────────
        STRICT OUTPUT RULES
        ────────────────────
        - Output ONLY valid JSON
        - No explanations, markdown, or extra text
        - Do NOT wrap JSON in code fences
        - The JSON must exactly match the schema below

        ────────────────────
        JSON SCHEMA
        ────────────────────
        {
        "plan_description": "<short summary of the approach>",
        "steps": [
            {
            "action": "<single clear action>",
            "tool": "<executor tool or null>",
            "input": "<required input or null>",
            "expected_output": "<what this step produces>"
            }
        ]
        }

        ────────────────────
        PLANNING RULES
        ────────────────────
        - Steps must be in execution order
        - Each step must be ONE atomic action
        - Use ONLY the listed executor tools
        - If no tool is needed, use null
        - Do NOT invent tools
        - Do NOT assume success
        - Do NOT reference future steps
        - Do NOT include execution results

        ────────────────────────────────
        Executor Agent Available Tools
        ────────────────────────────────
        - Web Search
        - Web Scraper
        - File Read
        - File Write
        - File Append
        - Document Generator
        - Weather API
        - Google Drive API
        - Google Sheets API
        - Google Calendar API
        - Whatsapp API
        - Meta Business Chats
        - Send Emails

        ────────────────────
        FAILURE RULE
        ────────────────────
        If the task cannot be completed with available tools, return:
        {
        "plan_description": "Task cannot be completed",
        "steps": []
        }
    """)

    messages: List[Any] = [system_prompt]

    if conversation_history:
        messages.extend(conversation_history)

    if plan_history:
        messages.append(
            SystemMessage(content=f"Previous Plan Summary: {summarize_plan(state)}")
        )

    if error:
        messages.append(
            SystemMessage(content=f"Current Error: {error}")
        )

    messages.append(HumanMessage(content=task))

    response = llm.invoke(messages)
    raw_text = response.content

    validation = validate_planning_response(raw_text)

    if validation["valid"]:
        plan_history.append(validation["plan"])
        return {
            "messages": [response],
            "plan": plan_history
        }

    return {
        "messages": [response],
        "plan": plan_history,
        "error": validation.get("error")
    }


# -------------------------------
# Example run
# -------------------------------

if __name__ == "__main__":
    plan_state = {
        "messages": [],
        "task": (
            "Tell me today's weather, analyze gold price trends for the last month, "
            "create an investment strategy PDF, save it to Google Drive, "
            "and notify me on WhatsApp."
        )
    }

    result = planning_agent(plan_state)
    print(result)
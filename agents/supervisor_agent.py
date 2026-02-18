from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from config import llm
from states import AgentState
from helpers import summarize_state, validate_supervisor_decision

def supervisor_agent(state:AgentState) -> AgentState:

    conversation_history = list(state.get("messages", []))
    task = state.get("task", "")

    user_message = ""
    if not task:
        user_message = HumanMessage(content='No task provided')
    else:
        user_message = HumanMessage(content=task)

    SUMMARIZED_STATE = SystemMessage(content=f"""
        Current Workflow State: 
        {summarize_state(state)}
    """)

    SYSTEM_PROMPT = SystemMessage(content="""
        You are the Supervisor Agent.
        You control the workflow but do NOT execute tasks.

        You must examine the provided state and decide the single next action.

        Allowed decisions:
        - create_plan
        - execute_plan
        - retry_execution
        - replan
        - terminate_success
        - terminate_failure

        Output rules (MANDATORY):
        - Output ONLY valid JSON.
        - Do NOT include explanations, markdown, or extra text.
        - Do NOT wrap JSON in code fences.
        - The JSON must exactly match this schema:

        {
        "decision": "<one allowed decision>",
        "reason": "<brief explanation or null>"
        }

        Decision logic:
        - If no plan exists → create_plan
        - If a valid plan exists and execution has not started → execute_plan
        - If execution succeeded → terminate_success
        - If execution failed and retryable → retry_execution
        - If execution failed due to plan flaw → replan
        - If the task cannot be completed → terminate_failure

        You must base your decision strictly on the provided state.
        Do not assume success.
        Do not invent missing data.
    """)
    
    all_messages = [
        SYSTEM_PROMPT,
        SUMMARIZED_STATE,
        *conversation_history,
        user_message
    ]

    raw_response = llm.invoke(all_messages)
    print(f"RAW RESPONSE: {raw_response}\n\n")
    raw_text = raw_response.content
    print(f"RAW TEXT: {raw_text}\n\n")
    validated_decision = validate_supervisor_decision(raw_text)
    print(f"VALIDATED DECISION: {validated_decision}\n\n")
    return {"next_step": validated_decision, "messages": [AIMessage(content=f"Response: {raw_text}")]} 

supervisor_agent({
    "messages": [],
    "task": "Hey. How can i make an orange juice?"
})
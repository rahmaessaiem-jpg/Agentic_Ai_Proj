
import asyncio
import sys

from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from langchain_mcp_adapters.client import MultiServerMCPClient

from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver

from config import GROQ_API_KEY, LLM_MODEL
from agent.state import AgentState
from agent.prompts import SYSTEM_PROMPT
from agent.reflection import verify_scientific_answer

from tools.sql_tool import query_database
from tools.web_tool import search_web

from utils.logger import log_tool_execution


# ==========================================
# 1. LLM
# ==========================================

llm = ChatGroq(
    model=LLM_MODEL,
    api_key=GROQ_API_KEY,
    temperature=0,
    max_tokens=1200
)


# ==========================================
# 2. MCP CLIENT
# ==========================================

mcp_client = MultiServerMCPClient(
    {
        "documents": {
            "transport": "stdio",
            "command": sys.executable,
            "args": ["-m", "mcp_server.document_server"]
        }
    }
)


async def load_mcp_tools():
    return await mcp_client.get_tools()


# Load MCP tools when this module is imported.
mcp_tools = asyncio.run(load_mcp_tools())

# Other existing tools
tools = [
    *mcp_tools,
    query_database,
    search_web
]

llm_with_tools = llm.bind_tools(tools)


# ==========================================
# 3. MAIN AGENT
# ==========================================

async def agent_node(state: AgentState):

    messages = state["messages"]

    # Get the current user question
    current_question_index = max(
        i for i, message in enumerate(messages)
        if getattr(message, "type", "") == "human"
    )

    current_messages = messages[current_question_index:]

    # Tools executed for this question only
    executed_tools = {
        message.name
        for message in current_messages
        if getattr(message, "type", "") == "tool"
    }

    remaining_tools = [
        tool for tool in tools
        if tool.name not in executed_tools
    ]

    llm_with_available_tools = llm.bind_tools(remaining_tools)

    response = await llm_with_available_tools.ainvoke(
        [
            {"role": "system", "content": SYSTEM_PROMPT},
            *messages
        ]
    )

    return {"messages": [response]}

# ==========================================
# 4. TOOL EXECUTION
# ==========================================

tool_node = ToolNode(tools)


async def execute_tools(state: AgentState):

    result = await tool_node.ainvoke(state)

    tool_calls = {}

    for message in state["messages"]:

        if getattr(message, "tool_calls", None):

            for call in message.tool_calls:
                tool_calls[call["id"]] = call

    for message in result["messages"]:

        call = tool_calls.get(message.tool_call_id, {})

        log_tool_execution(
            tool_name=message.name,
            arguments=call.get("args", {}),
            observation=message.content
        )

    return result


# ==========================================
# 5. SCIENTIFIC VERIFICATION AGENT
# ==========================================

async def scientific_verification_node(state: AgentState):

    messages = state["messages"]

    # Get the latest final AI answer
    draft_answer = ""

    for message in reversed(messages):

        if (
            getattr(message, "type", "") == "ai"
            and not getattr(message, "tool_calls", None)
            and message.content
        ):
            draft_answer = message.content
            break

    # Collect evidence from tool observations
    evidence_parts = []

    for message in messages:

        if getattr(message, "type", "") == "tool":

            evidence_parts.append(
                f"TOOL: {message.name}\n"
                f"OBSERVATION:\n{message.content}"
            )

    evidence = "\n\n".join(evidence_parts)

    # Find the original question
    question = ""

    for message in messages:

        if getattr(message, "type", "") == "human":

            question = message.content
            break

    print("\nSCIENTIFIC VERIFICATION STARTED")

    try:

        verification_result = await verify_scientific_answer(
            question=question,
            draft_answer=draft_answer,
            evidence=evidence
        )

    except Exception as error:

        error_message = str(error)

        if "429" in error_message or "rate_limit" in error_message.lower():

            print("Verification skipped: Groq rate limit reached.")

            return {
                "reflection_status": "SKIPPED",
                "verification_feedback": (
                    "Verification could not be performed because "
                    "the LLM request limit was reached."
                )
            }

        raise

    print("\nVERIFICATION RESULT:")
    print(verification_result)

    status = (
        "PASS"
        if "STATUS: PASS" in verification_result.upper()
        else "REVISE"
    )

    current_count = state.get("reflection_count", 0)
    new_count = current_count + 1

    updates = {
        "reflection_status": status,
        "reflection_count": new_count,
        "verification_feedback": verification_result
    }

    # Allow only one revision attempt
    if status == "REVISE" and new_count == 1:

        updates["messages"] = [
            HumanMessage(
                content=(
                    "The Scientific Verification Agent found "
                    "unsupported claims in your answer.\n\n"
                    f"VERIFICATION FEEDBACK:\n{verification_result}\n\n"
                    "Revise your answer using only the retrieved evidence. "
                    "Remove unsupported claims and explain limitations."
                )
            )
        ]

    return updates


# ==========================================
# 6. ROUTING
# ==========================================

def route_after_agent(state: AgentState):

    last_message = state["messages"][-1]

    if getattr(last_message, "tool_calls", None):
        return "tools"

    return "verification"


def route_after_verification(state: AgentState):

    status = state.get("reflection_status", "")

    if (
        status == "REVISE"
        and state.get("reflection_count", 0) == 1
    ):
        return "agent"

    return END


# ==========================================
# 7. BUILD GRAPH
# ==========================================

builder = StateGraph(AgentState)

builder.add_node("agent", agent_node)
builder.add_node("tools", execute_tools)
builder.add_node(
    "scientific_verification",
    scientific_verification_node
)

builder.add_edge(START, "agent")

builder.add_conditional_edges(
    "agent",
    route_after_agent,
    {
        "tools": "tools",
        "verification": "scientific_verification"
    }
)

builder.add_edge("tools", "agent")

builder.add_conditional_edges(
    "scientific_verification",
    route_after_verification,
    {
        "agent": "agent",
        END: END
    }
)


# ==========================================
# 8. MEMORY
# ==========================================

memory = MemorySaver()

graph = builder.compile(checkpointer=memory)

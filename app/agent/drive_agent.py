"""
LangGraph agent that can call the Google Drive get_files() tool.

Graph flow:
  START → router_node ─→ greeting_node → END
                      ↘→ llm_node → tool_node (if tool call) → llm_node → ... → END

Nodes:
  - router_node   : classifies the user message as 'greeting' or 'drive'
  - greeting_node : handles greetings / small-talk without touching Drive
  - llm_node      : calls the LLM (with Drive tool bound); retries across models
  - tool_node     : executes any tool calls the LLM requested
"""

from typing import Annotated, Literal, TypedDict

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages

from app.services.drive_service import list_files
from app.services.llm import get_llm, get_classifier_llm


# ── 1. Tool definition ───────────────────────────────────────────────────────

@tool
def list_drive_files() -> list[dict]:
    """List all files in the user's Google Drive. Returns a list of files with id, name, and mimeType."""
    return list_files()


TOOLS = [list_drive_files]
TOOL_MAP = {t.name: t for t in TOOLS}


# ── 2. Graph state ───────────────────────────────────────────────────────────

class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    intent: str  # 'greeting' | 'drive' — set by router_node


# ── 3. Prompts ───────────────────────────────────────────────────────────────

DRIVE_SYSTEM_PROMPT = SystemMessage(
    content=(
        "You are a helpful AI assistant with access to the user's Google Drive. "
        "When the user asks about their files, use the `list_drive_files` tool to fetch them. "
        "Each file has: id, name, mimeType, webViewLink (open in browser), and webContentLink (direct download). "
        "ALWAYS include the download or view link for every file you mention. "
        "If a file has a webContentLink, use that as the download link. "
        "If only webViewLink is available (e.g. Google Docs/Sheets/Slides), use that instead. "
        "Format links in markdown: [Download](url) or [Open](url). "
        "Files are already deduplicated — never show the same file name twice. "
        "Present results in a clean, readable list."
    )
)


# ── 4. Node: router ──────────────────────────────────────────────────────────

_GREETING_KEYWORDS = {
    "hi", "hello", "hey", "howdy", "hiya", "good morning", "good afternoon",
    "good evening", "what's up", "whats up", "sup", "greetings", "yo",
    "how are you", "how r u", "how's it going", "hows it going",
}


def router_node(state: AgentState) -> AgentState:
    """
    Classify the latest user message as 'greeting' or 'drive'.
    Uses simple keyword matching — fast and free, no LLM call needed.
    """
    last_message = state["messages"][-1]
    text = last_message.content.strip().lower()

    intent: Literal["greeting", "drive"] = (
        "greeting" if any(kw in text for kw in _GREETING_KEYWORDS) else "drive"
    )
    return {"intent": intent, "messages": []}


def route_after_router(state: AgentState) -> str:
    """Conditional edge: send to 'greeting' or 'llm' based on intent."""
    return state["intent"]


# ── 5. Node: greeting ────────────────────────────────────────────────────────

def greeting_node(state: AgentState) -> AgentState:
    """Handle greetings and small-talk with a static fallback response."""
    fallback = AIMessage(content="Hello! How can I help you with your Google Drive today?")
    return {"messages": [fallback]}


# ── 6. Node: llm (Drive) ─────────────────────────────────────────────────────

def _get_llm_with_tools(model: str):
    """Return an LLM instance bound to Drive tools."""
    return get_llm(model).bind_tools(TOOLS)


def llm_node(state: AgentState) -> AgentState:
    """Call the LLM with Drive tools bound. Tries models in order until one succeeds."""
    models = get_classifier_llm()
    messages = [DRIVE_SYSTEM_PROMPT] + state["messages"]

    last_error = None
    for model in models:
        try:
            llm = _get_llm_with_tools(model)
            response = llm.invoke(messages)
            return {"messages": [response]}
        except Exception as e:
            last_error = e
            continue

    raise RuntimeError(f"All models failed. Last error: {last_error}")


# ── 7. Node: tool executor ───────────────────────────────────────────────────

def tool_node(state: AgentState) -> AgentState:
    """Execute any tool calls requested by the LLM."""
    last_message = state["messages"][-1]
    tool_messages: list[ToolMessage] = []

    for tool_call in last_message.tool_calls:
        tool_fn = TOOL_MAP.get(tool_call["name"])
        result = (
            tool_fn.invoke(tool_call["args"])
            if tool_fn
            else f"Unknown tool: {tool_call['name']}"
        )
        tool_messages.append(
            ToolMessage(
                content=str(result),
                tool_call_id=tool_call["id"],
            )
        )

    return {"messages": tool_messages}


def should_use_tool(state: AgentState) -> str:
    """Return 'tool' if the LLM wants to call a tool, otherwise 'end'."""
    last_message = state["messages"][-1]
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tool"
    return "end"


# ── 8. Build graph ───────────────────────────────────────────────────────────

def build_drive_agent():
    graph = StateGraph(AgentState)

    graph.add_node("router", router_node)
    graph.add_node("greeting", greeting_node)
    graph.add_node("llm", llm_node)
    graph.add_node("tools", tool_node)

    graph.add_edge(START, "router")

    graph.add_conditional_edges(
        "router",
        route_after_router,
        {"greeting": "greeting", "drive": "llm"},
    )

    graph.add_edge("greeting", END)

    graph.add_conditional_edges(
        "llm",
        should_use_tool,
        {"tool": "tools", "end": END},
    )
    graph.add_edge("tools", "llm")

    return graph.compile()


# Singleton — compiled once at import time
drive_agent = build_drive_agent()


# ── 9. Public helper ─────────────────────────────────────────────────────────

def run_drive_agent(user_message: str, history: list | None = None) -> str:
    """
    Run the agent with a plain text user message and optional conversation history.

    history items are dicts/objects with 'role' ("user" | "assistant") and 'content'.
    They are converted to LangChain messages and prepended so the LLM has full context.
    """
    prior: list[BaseMessage] = []
    for msg in (history or []):
        role = msg.role if hasattr(msg, "role") else msg["role"]
        content = msg.content if hasattr(msg, "content") else msg["content"]
        if role == "user":
            prior.append(HumanMessage(content=content))
        elif role == "assistant":
            prior.append(AIMessage(content=content))

    all_messages = prior + [HumanMessage(content=user_message)]
    result = drive_agent.invoke({"messages": all_messages, "intent": ""})
    return result["messages"][-1].content

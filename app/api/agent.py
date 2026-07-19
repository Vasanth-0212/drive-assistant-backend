from fastapi import APIRouter
from pydantic import BaseModel

from app.agent.drive_agent import run_drive_agent

router = APIRouter(prefix="/agent", tags=["Agent"])


class ChatMessage(BaseModel):
    role: str    # "user" | "assistant"
    content: str


class ChatRequest(BaseModel):
    message: str
    history: list[ChatMessage] = []


class ChatResponse(BaseModel):
    response: str


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    """Send a message with conversation history to the Drive AI agent."""
    response = run_drive_agent(request.message, request.history)
    return ChatResponse(response=response)

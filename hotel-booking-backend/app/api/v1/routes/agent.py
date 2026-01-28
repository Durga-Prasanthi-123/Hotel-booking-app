from fastapi import APIRouter, Body
from pydantic import BaseModel
from typing import List, Optional, Any, Dict
from app.services.ai_agent_service import ai_agent_service
from app.api.deps import get_current_user_optional
from fastapi import APIRouter, Body, Depends

router = APIRouter()

class ChatRequest(BaseModel):
    query: str
    history: Optional[List[Dict[str, str]]] = []  # List of {"role": "user/model", "content": "..."}
    language: Optional[str] = 'en'

class ChatResponse(BaseModel):
    response_text: str
    results: List[Any]
    analysis: Any
    action: Optional[str] = None
    action_required: Optional[str] = None
    booking_payload: Optional[Dict[str, Any]] = None

@router.post("/chat", response_model=ChatResponse)
async def chat_with_agent(
    request: ChatRequest,
    current_user: Optional[Dict[str, Any]] = Depends(get_current_user_optional)
):
    """
    Endpoint for the AI Agent Chatbot.
    Accepts a natural language query and returns recommendations with explanation.
    """
    print(f"Received Chat Request: {request.query}, History: {len(request.history)} msgs, User: {current_user.get('email') if current_user else 'Guest'}")
    result = await ai_agent_service.process_user_query(request.query, request.history, current_user, request.language)
    return result

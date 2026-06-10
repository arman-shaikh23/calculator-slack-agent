from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
import logging

from app.models.schemas import ChatRequest, ChatResponse
from app.agent.planner import Planner
from app.agent.memory import Memory

router = APIRouter()
logger = logging.getLogger("agent.routes.chat")

# For simplicity in this demo, a single global memory is used.
# In production, use session-based or user-based memory.
global_memory = Memory()

@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """
    Standard chat endpoint without streaming.
    """
    try:
        planner = Planner()
        answer = await planner.run(request.message, global_memory)
        return ChatResponse(answer=answer)
    except Exception as e:
        logger.error(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/chat/stream")
async def chat_stream_endpoint(request: ChatRequest):
    """
    Streaming chat endpoint.
    """
    try:
        planner = Planner()
        return StreamingResponse(
            planner.run_stream(request.message, global_memory),
            media_type="text/event-stream"
        )
    except Exception as e:
        logger.error(f"Chat stream error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/chat/memory")
async def clear_memory():
    global_memory.clear()
    return {"message": "Memory cleared."}

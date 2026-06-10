from pydantic import BaseModel, Field
from typing import Optional, List, Any, Dict

class ChatRequest(BaseModel):
    message: str = Field(..., description="The message from the user")

class ChatResponse(BaseModel):
    answer: str = Field(..., description="The final answer from the agent")

class ToolExecuteRequest(BaseModel):
    tool_name: str
    tool_input: Dict[str, Any]

class ToolExecuteResponse(BaseModel):
    result: Any
    error: Optional[str] = None

class CalculatorRequest(BaseModel):
    expression: str

class SearchRequest(BaseModel):
    query: str

class SlackRequest(BaseModel):
    message: str

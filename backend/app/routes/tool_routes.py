from fastapi import APIRouter, HTTPException
import logging

from app.models.schemas import CalculatorRequest, SearchRequest, SlackRequest, ToolExecuteResponse
from app.tools.calculator_tool import CalculatorTool
from app.tools.search_tool import SearchTool
from app.tools.slack_tool import SlackTool

router = APIRouter()
logger = logging.getLogger("agent.routes.tools")

@router.post("/tools/calculator", response_model=ToolExecuteResponse)
async def tool_calculator(request: CalculatorRequest):
    try:
        result = CalculatorTool.execute(request.expression)
        if "error" in result:
            return ToolExecuteResponse(result=None, error=result["error"])
        return ToolExecuteResponse(result=result)
    except Exception as e:
        logger.error(f"Calculator endpoint error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/tools/search", response_model=ToolExecuteResponse)
async def tool_search(request: SearchRequest):
    try:
        result = SearchTool.execute(request.query)
        if "error" in result:
            return ToolExecuteResponse(result=None, error=result["error"])
        return ToolExecuteResponse(result=result)
    except Exception as e:
        logger.error(f"Search endpoint error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/tools/slack", response_model=ToolExecuteResponse)
async def tool_slack(request: SlackRequest):
    try:
        result = SlackTool.execute(request.message)
        if "error" in result:
            return ToolExecuteResponse(result=None, error=result["error"])
        return ToolExecuteResponse(result=result)
    except Exception as e:
        logger.error(f"Slack endpoint error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

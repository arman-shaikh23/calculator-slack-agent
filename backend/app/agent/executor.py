from typing import Dict, Any, Tuple
import logging

from app.tools.calculator_tool import CalculatorTool
from app.tools.search_tool import SearchTool
from app.tools.slack_tool import SlackTool

logger = logging.getLogger("agent.executor")

class Executor:
    def __init__(self):
        self.tools = {
            CalculatorTool.name: CalculatorTool,
            SearchTool.name: SearchTool,
            SlackTool.name: SlackTool
        }

    def execute_tool(self, tool_name: str, tool_input: str) -> str:
        """
        Executes the specified tool with the given input.
        """
        if tool_name not in self.tools:
            return f"Error: Tool '{tool_name}' not found. Available tools: {', '.join(self.tools.keys())}"
            
        tool_cls = self.tools[tool_name]
        logger.info(f"Executing {tool_name} with input: {tool_input}")
        
        try:
            if tool_name == "calculator":
                # input is the expression string
                result = tool_cls.execute(tool_input)
            elif tool_name == "search":
                # input is the search query
                result = tool_cls.execute(tool_input)
            elif tool_name == "slack":
                # input is the message
                result = tool_cls.execute(tool_input)
            else:
                result = {"error": "Unknown tool execution path"}
                
            return str(result)
        except Exception as e:
            logger.error(f"Error executing {tool_name}: {e}")
            return f"Error: {str(e)}"

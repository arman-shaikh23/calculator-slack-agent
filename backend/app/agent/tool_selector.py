from typing import Dict, Any

class ToolSelector:
    """
    Conceptual layer for tool selection.
    In a pure ReAct agent, the LLM performs the tool selection.
    This class can be used to format the available tools into the system prompt.
    """
    @staticmethod
    def get_tool_descriptions(tools: Dict[str, Any]) -> str:
        desc = []
        for i, (name, tool) in enumerate(tools.items(), 1):
            desc.append(f"{i}. {name}: {tool.description}")
        return "\n".join(desc)

from duckduckgo_search import DDGS
from typing import Dict, Any, List
import logging

logger = logging.getLogger("agent.search_tool")

class SearchTool:
    name = "search"
    description = "Useful for searching the internet for current events, facts, or information you do not know. Provide a concise search query."

    @staticmethod
    def execute(query: str, max_results: int = 3) -> Dict[str, Any]:
        """
        Executes a web search using DuckDuckGo.
        Returns top 3 results with title, url, and snippet.
        """
        logger.info(f"Executing search for query: {query}")
        try:
            results = []
            with DDGS() as ddgs:
                ddgs_results = list(ddgs.text(query, max_results=max_results, backend="lite"))
                
                for r in ddgs_results:
                    results.append({
                        "title": r.get("title", ""),
                        "url": r.get("href", ""),
                        "snippet": r.get("body", "")
                    })
            
            if not results:
                return {"error": "No results found."}
                
            return {"results": results}
        except Exception as e:
            logger.error(f"Search tool error: {str(e)}")
            return {"error": f"Search failed: {str(e)}"}

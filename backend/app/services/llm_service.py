import os
import json
import httpx
import logging
from typing import List, Dict, Any, AsyncGenerator
from tenacity import retry, wait_exponential, stop_after_attempt, retry_if_exception_type

from app.config.settings import settings

logger = logging.getLogger("agent.llm")

# NVIDIA NIM API Endpoint
NVIDIA_API_URL = "https://integrate.api.nvidia.com/v1/chat/completions"

class LLMServiceError(Exception):
    pass

class LLMService:
    def __init__(self):
        self.api_key = settings.NVIDIA_NIM_API_KEY
        self.model = settings.NVIDIA_NIM_MODEL
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }

    @retry(
        wait=wait_exponential(multiplier=1, min=2, max=10),
        stop=stop_after_attempt(3),
        retry=retry_if_exception_type((httpx.HTTPStatusError, httpx.RequestError)),
        reraise=True
    )
    async def chat_completion(self, messages: List[Dict[str, str]], temperature: float = 0.7, max_tokens: int = 1024) -> str:
        """
        Standard non-streaming completion.
        """
        if not self.api_key:
            raise LLMServiceError("NVIDIA_NIM_API_KEY is not set.")
            
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stop": ["\nObservation:"]
        }
        
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                NVIDIA_API_URL,
                headers=self.headers,
                json=payload
            )
            
            if response.status_code == 429:
                logger.warning("Rate limit hit (429). Retrying...")
                response.raise_for_status()
                
            if response.status_code >= 500:
                logger.warning(f"Server error ({response.status_code}). Retrying...")
                response.raise_for_status()
                
            response.raise_for_status()
            
            data = response.json()
            return data["choices"][0]["message"]["content"]

    async def chat_completion_stream(self, messages: List[Dict[str, str]], temperature: float = 0.2, max_tokens: int = 1024) -> AsyncGenerator[str, None]:
        """
        Streaming completion.
        """
        if not self.api_key:
            yield json.dumps({"error": "NVIDIA_NIM_API_KEY is not set."})
            return

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": True,
            "stop": ["\nObservation:"]
        }
        
        async with httpx.AsyncClient(timeout=120.0) as client:
            try:
                async with client.stream("POST", NVIDIA_API_URL, headers=self.headers, json=payload) as response:
                    response.raise_for_status()
                    async for line in response.aiter_lines():
                        if line.startswith("data: "):
                            data_str = line[6:]
                            if data_str == "[DONE]":
                                break
                            try:
                                data = json.loads(data_str)
                                if "choices" in data and len(data["choices"]) > 0:
                                    delta = data["choices"][0].get("delta", {})
                                    if "content" in delta:
                                        yield delta["content"]
                            except json.JSONDecodeError:
                                pass
            except Exception as e:
                logger.error(f"Streaming error: {e}")
                yield f"\n[Error: {str(e)}]"

llm_service = LLMService()

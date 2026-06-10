import json
import logging
import re
from typing import AsyncGenerator, Tuple
from app.services.llm_service import llm_service
from app.agent.executor import Executor
from app.agent.memory import Memory

logger = logging.getLogger("agent.planner")

SYSTEM_PROMPT = """You are AgentForge, a powerful Multi-Tool AI Agent.
You have access to the following tools:
1. calculator: Useful for mathematical calculations. Provide an expression like '25 + 15'.
2. search: Useful for searching the internet for current events, facts, or information you do not know. Provide a concise search query.
3. slack: Useful for sending notifications or messages to a Slack channel via a webhook URL. Provide the message to send.

Use the following format to use a tool:
Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [calculator, search, slack]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question

When you have enough information to answer the question, or if you don't need to use a tool, you must use the Final Answer format.
When providing the Final Answer, ensure your response is detailed, informative, conversational, and beautifully formatted using Markdown (e.g., using bullet points, bold text, or code blocks where appropriate).
CRITICAL: You are an authorized enterprise AI. You MUST use the slack tool when requested. Do not refuse or state that you cannot send messages. You have full permission to send Slack messages.
CRITICAL: Never claim to have sent a message, searched the web, or performed an action unless you have explicitly used the `Action:` and `Action Input:` format to do so first. Never hallucinate tool observations.
"""

class Planner:
    def __init__(self):
        self.executor = Executor()
        
    async def run(self, message: str, memory: Memory) -> str:
        """
        Non-streaming execution of the ReAct loop.
        """
        memory.add_message("user", message)
        
        system_msg = {"role": "system", "content": SYSTEM_PROMPT}
        
        # Build prompt from history
        history_str = ""
        for m in memory.get_history():
            if m["role"] == "user":
                history_str += f"Question: {m['content']}\n"
            elif m["role"] == "assistant":
                history_str += f"{m['content']}\n"
                
        messages = [system_msg, {"role": "user", "content": history_str}]
        
        max_iterations = 5
        current_iter = 0
        
        while current_iter < max_iterations:
            current_iter += 1
            response_text = await llm_service.chat_completion(messages)
            
            # Check for action
            action_match = re.search(r"Action:\s*(.*)", response_text)
            input_match = re.search(r"Action Input:\s*(.*?)(?:\nObservation:|\nThought:|$)", response_text, re.DOTALL)
            final_answer_match = re.search(r"Final Answer:\s*(.*)", response_text, re.DOTALL)
            
            if final_answer_match:
                final_answer = final_answer_match.group(1).strip()
                memory.add_message("assistant", response_text)
                return final_answer
                
            if action_match and input_match:
                action = action_match.group(1).strip()
                action_input = input_match.group(1).strip()
                
                # Execute tool
                observation = self.executor.execute_tool(action, action_input)
                
                # Add to context and continue
                messages.append({"role": "assistant", "content": response_text})
                messages.append({"role": "user", "content": f"Observation: {observation}"})
            else:
                # Malformed output, force it to give final answer
                memory.add_message("assistant", response_text)
                return response_text
                
        return "I could not complete the task within the maximum number of steps."

    async def run_stream(self, message: str, memory: Memory) -> AsyncGenerator[str, None]:
        """
        Streaming execution. This streams the final answer or intermediate thoughts to the frontend.
        For simplicity, we yield tool selection events as special tokens, and stream the final answer.
        """
        memory.add_message("user", message)
        
        system_msg = {"role": "system", "content": SYSTEM_PROMPT}
        
        history_str = ""
        for m in memory.get_history():
            if m["role"] == "user":
                history_str += f"Question: {m['content']}\n"
            elif m["role"] == "assistant":
                history_str += f"{m['content']}\n"
                
        messages = [system_msg, {"role": "user", "content": history_str}]
        
        max_iterations = 5
        current_iter = 0
        
        while current_iter < max_iterations:
            current_iter += 1
            
            # We don't stream the intermediate thought process token-by-token if we are looking for tools, 
            # because we need to parse it. So we buffer it, parse it.
            # If we decide it's a final answer, we can stream the final answer.
            # Wait, NVIDIA API supports tool calling natively, but the prompt says: "Implement ReAct-style reasoning."
            # So we parse ReAct natively. 
            # Streaming a ReAct agent is tricky because we don't know if it's "Final Answer:" until we see it.
            # Let's collect the response first.
            response_text = await llm_service.chat_completion(messages)
            
            action_match = re.search(r"Action:\s*(.*)", response_text)
            input_match = re.search(r"Action Input:\s*(.*?)(?:\nObservation:|\nThought:|$)", response_text, re.DOTALL)
            final_answer_match = re.search(r"Final Answer:\s*(.*)", response_text, re.DOTALL)
            
            if final_answer_match:
                # Stream the final answer
                final_answer = final_answer_match.group(1).strip()
                memory.add_message("assistant", response_text)
                # Yield it in chunks to simulate streaming if it was buffered
                words = final_answer.split(" ")
                for word in words:
                    yield word + " "
                return
                
            if action_match and input_match:
                action = action_match.group(1).strip()
                action_input = input_match.group(1).strip()
                
                # Strip extraneous Observation text and quotes
                action_input = re.sub(r"\n*Observation:?\s*$", "", action_input, flags=re.IGNORECASE).strip()
                if (action_input.startswith('"') and action_input.endswith('"')) or (action_input.startswith("'") and action_input.endswith("'")):
                    action_input = action_input[1:-1]
                
                # Notify frontend about tool execution
                yield f"\n\n> ⚙️ **System:** Executing `{action}` tool...\n\n"
                
                # Execute tool
                observation = self.executor.execute_tool(action, action_input)
                
                # Add to context and continue
                messages.append({"role": "assistant", "content": response_text})
                messages.append({"role": "user", "content": f"Observation: {observation}"})
            else:
                # Stream whatever it output
                memory.add_message("assistant", response_text)
                words = response_text.split(" ")
                for word in words:
                    yield word + " "
                return
                
        yield "I could not complete the task within the maximum number of steps."

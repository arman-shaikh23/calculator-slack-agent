import httpx
import logging
from typing import Dict, Any
from app.config.settings import settings

logger = logging.getLogger("agent.slack_tool")

class SlackTool:
    name = "slack"
    description = "Useful for sending notifications or messages to a Slack channel via a webhook URL. Provide the message to send."

    @staticmethod
    def execute(message: str) -> Dict[str, Any]:
        """
        Sends a message to the configured Slack Webhook.
        """
        webhook_url = settings.SLACK_WEBHOOK_URL
        if not webhook_url:
            return {"error": "SLACK_WEBHOOK_URL is not configured in the environment."}
            
        logger.info(f"Sending message to Slack: {message}")
        
        try:
            payload = {"text": message}
            # using httpx synchronously or requests
            with httpx.Client(timeout=10.0) as client:
                response = client.post(webhook_url, json=payload)
                response.raise_for_status()
                
            return {"success": True, "details": "Message sent successfully to Slack."}
        except httpx.HTTPStatusError as e:
            logger.error(f"Slack HTTP error: {e.response.text}")
            return {"error": f"Slack returned error: {e.response.status_code} - {e.response.text}"}
        except Exception as e:
            logger.error(f"Slack tool error: {str(e)}")
            return {"error": f"Failed to send Slack message: {str(e)}"}

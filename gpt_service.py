"""
OpenRouter service module for AI response generation.
Uses the OpenRouter OpenAI-compatible chat completions API.
"""

import json
import logging
from typing import Generator, Optional

import requests

logger = logging.getLogger(__name__)


class OpenRouterService:
    """Service for interacting with OpenRouter models."""

    def __init__(
        self,
        api_key: str,
        model: str = "openai/gpt-4o-mini",
        base_url: str = "https://openrouter.ai/api/v1",
        app_name: str = "AI Chatbot",
    ):
        self.api_key = api_key
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.chat_endpoint = f"{self.base_url}/chat/completions"
        self.models_endpoint = f"{self.base_url}/models"
        self.timeout = 120
        self.app_name = app_name

    @property
    def headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost",
            "X-Title": self.app_name,
        }

    def check_connection(self) -> bool:
        """Check if OpenRouter is reachable and the API key is valid."""
        if not self.api_key:
            logger.error("OpenRouter API key is missing")
            return False

        try:
            response = requests.get(
                self.models_endpoint,
                headers=self.headers,
                timeout=10,
            )
            if response.status_code == 200:
                logger.info("Successfully connected to OpenRouter")
                return True

            logger.error(f"OpenRouter connection failed: {response.status_code}")
        except requests.exceptions.ConnectionError:
            logger.error("Failed to connect to OpenRouter")
        except Exception as e:
            logger.error(f"Error checking OpenRouter connection: {e}")

        return False

    def check_model_available(self, model_name: str = None) -> bool:
        """Check whether the requested model is listed by OpenRouter."""
        model_to_check = model_name or self.model

        try:
            response = requests.get(
                self.models_endpoint,
                headers=self.headers,
                timeout=10,
            )
            if response.status_code == 200:
                data = response.json()
                models = []
                for item in data.get("data", []):
                    model_id = item.get("id") or item.get("name")
                    if model_id:
                        models.append(model_id)

                is_available = model_to_check in models
                if is_available:
                    logger.info(f"Model '{model_to_check}' is available")
                else:
                    logger.warning(f"Model '{model_to_check}' is not available")
                    logger.info(f"Available models: {models[:10]}")

                return is_available
        except Exception as e:
            logger.error(f"Error checking model availability: {e}")

        return False

    def generate_response(self, prompt, system_prompt: str = None) -> Optional[str]:
        """Generate AI response from OpenRouter."""
        try:
            if isinstance(prompt, list):
                messages = prompt
            else:
                messages = []
                if system_prompt:
                    messages.append({"role": "system", "content": system_prompt})

                messages.append({"role": "user", "content": prompt})

            payload = {
                "model": self.model,
                "messages": messages,
                "temperature": 0.7,
                "top_p": 0.9,
                "stream": False,
            }

            logger.info(f"Sending prompt to OpenRouter model {self.model}: {str(prompt)[:50]}...")

            response = requests.post(
                self.chat_endpoint,
                headers=self.headers,
                json=payload,
                timeout=self.timeout,
            )

            if response.status_code == 200:
                result = response.json()
                choices = result.get("choices", [])
                if choices:
                    generated_text = choices[0].get("message", {}).get("content", "").strip()
                    if generated_text:
                        logger.info("Response generated successfully")
                        return generated_text

                logger.warning("Empty response from OpenRouter")
                return None

            logger.error(f"OpenRouter API error: {response.status_code} - {response.text}")
            return None

        except requests.exceptions.Timeout:
            logger.error("Request to OpenRouter timed out")
            return None
        except requests.exceptions.ConnectionError:
            logger.error("Connection error with OpenRouter service")
            return None
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return None

    def generate_response_stream(self, prompt, system_prompt: str = None) -> Generator:
        """Generate AI response with streaming for real-time display."""
        try:
            if isinstance(prompt, list):
                messages = prompt
            else:
                messages = []
                if system_prompt:
                    messages.append({"role": "system", "content": system_prompt})

                messages.append({"role": "user", "content": prompt})

            payload = {
                "model": self.model,
                "messages": messages,
                "temperature": 0.7,
                "top_p": 0.9,
                "stream": True,
            }

            logger.info(f"Starting streaming response for prompt: {str(prompt)[:50]}...")

            response = requests.post(
                self.chat_endpoint,
                headers=self.headers,
                json=payload,
                timeout=self.timeout,
                stream=True,
            )

            if response.status_code == 200:
                for line in response.iter_lines():
                    if not line:
                        continue

                    decoded = line.decode("utf-8")
                    if decoded.startswith("data: "):
                        decoded = decoded[6:]

                    if decoded == "[DONE]":
                        break

                    try:
                        data = json.loads(decoded)
                        chunk = data.get("choices", [{}])[0].get("delta", {}).get("content", "")
                        if chunk:
                            yield chunk
                    except json.JSONDecodeError:
                        logger.warning("Invalid JSON in stream response")
                        continue
            else:
                logger.error(f"OpenRouter API error: {response.status_code} - {response.text}")
                yield f"Error: {response.status_code}"

        except requests.exceptions.Timeout:
            logger.error("Streaming request to OpenRouter timed out")
            yield "Error: Request timed out"
        except requests.exceptions.ConnectionError:
            logger.error("Connection error with OpenRouter service during streaming")
            yield "Error: Connection failed"
        except Exception as e:
            logger.error(f"Error in streaming response: {e}")
            yield f"Error: {str(e)}"

    def create_chat_prompt(self, user_message: str, chat_history: list = None) -> list:
        """Create a formatted message list from chat history for context."""
        messages = []

        system_context = """You are a helpful AI assistant. Provide clear, concise, and accurate responses.
If you don't know something, say so honestly. Be conversational and friendly."""
        messages.append({"role": "system", "content": system_context})

        if chat_history:
            for msg in chat_history[-5:]:
                role = "user" if msg.get('message_type') == 'user' else "assistant"
                content = msg.get('content', '')
                messages.append({"role": role, "content": content})

        messages.append({"role": "user", "content": user_message})

        return messages

    def set_model(self, model_name: str) -> bool:
        """Change the model to use."""
        self.model = model_name
        logger.info(f"Model changed to: {model_name}")
        return True


# Backward-compatible alias for existing imports.
OllamaService = OpenRouterService

import os
import logging
from typing import Optional, List, Any, Dict
from openai import OpenAI
from openai.types.chat import ChatCompletionMessageParam
from config import API_URL, TEMPERATURE, MAX_OUTPUT_TOKENS, MODEL

logger = logging.getLogger(__name__)



class PromptManager:
    def __init__(self, system_prompt: str):
        """
        Initialize the PromptManager.
        handles the prompt logic needed for the llm api
        Args:
            system_prompt: The base system prompt to use

        Raises:
            ValueError: If system prompt is empty
        """
        if not system_prompt or not system_prompt.strip():
            raise ValueError("System prompt cannot be empty")

        self.__system_prompt = system_prompt.strip()

    def get_messages(
        self, user_query: str, context: Optional[Dict[str, Any]] = None
    ) -> List[ChatCompletionMessageParam]:
        """
        Build the message array for the LLM request.

        Args:
            user_query: The user's query
            context: Optional context to inject into the prompt

        Returns:
            List of message dictionaries for the API call

        Raises:
            ValueError: If user query is empty
        """
        if not user_query or not user_query.strip():
            raise ValueError("User query cannot be empty")

        system_content = self.__system_prompt

        if context:
            context_str = self._format_context(context)
            system_content = f"{system_content}\n\nContext: {context_str}"

        return [
            {"role": "system", "content": system_content},
            {"role": "user", "content": user_query.strip()},
        ]

    def update_system_prompt(self, new_prompt: str) -> None:
        """
        Update the system prompt.

        Args:
            new_prompt: The new system prompt to use

        Raises:
            ValueError: If the new prompt is empty
        """
        if not new_prompt or not new_prompt.strip():
            raise ValueError("System prompt cannot be empty")

        self.__system_prompt = new_prompt.strip()
        logger.info("System prompt updated successfully")

    def _format_context(self, context: Dict[str, Any]) -> str:
        """
        Format context dictionary into a string for the prompt.

        Args:
            context: Context dictionary

        Returns:
            Formatted context string
        """
        formatted_items = []
        for key, value in context.items():
            formatted_items.append(f"{key}: {value}")
        return " | ".join(formatted_items)


class LLMClient:
    """
    Handles request to LLM API
    """

    def __init__(self, api_key: Optional[str] = None, api_url: str = API_URL):
        """
        Initialize the LLM client.

        Args:
            api_key: API key. If None, will read from GROQ_API_KEY env var
            api_url: Base URL for the API endpoint

        Raises:
            ValueError: If API key is not provided or found
            ConnectionError: If client initialization fails
        """
        self.__api_key = api_key or os.getenv("GROQ_API_KEY")
        self.__api_url = api_url

        if not self.__api_key:
            raise ValueError(
                "GROQ_API_KEY environment variable is not set and no api_key provided"
            )

        try:
            self.__client = OpenAI(api_key=self.__api_key, base_url=self.__api_url)
        except Exception as e:
            raise ConnectionError(f"Failed to initialize OpenAI client: {str(e)}")

    # @property
    # def api_url(self) -> str:
    #     """Get the API URL (read-only property)."""
    #     return self.__api_url

    def send_request(
        self,
        messages: List[ChatCompletionMessageParam],
        model: str = MODEL,
        temperature: float = TEMPERATURE,
        max_tokens: int = MAX_OUTPUT_TOKENS,
    ) -> str:
        """
        Send a request to the LLM API.

        Returns:
            Raw response content from the API

        Raises:
            ValueError: If response is empty
            ConnectionError: If API request fails
            Exception: For other API errors
        """
        try:
            # logger.info(f"Sending request to model: {model}")

            response = self.__client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )

            # Extract the response content
            if not response.choices or not response.choices[0].message.content:
                raise ValueError("Empty response from LLM")

            content = response.choices[0].message.content.strip()
            logger.debug(f"Received response: {content[:100]}...")

            return content

        except Exception as e:
            error_msg = f"API request failed: {str(e)}"
            logger.error(error_msg)

            if any(
                keyword in str(e).lower()
                for keyword in ["connection", "timeout", "network", "unreachable"]
            ):
                raise ConnectionError(error_msg)
            else:
                raise Exception(error_msg) from e

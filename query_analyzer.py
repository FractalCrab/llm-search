import json
import logging
from typing import Dict, Any, Optional, List
from llm import LLMClient, PromptManager
from parser import ResponseParser
from config import API_URL, TEMPERATURE, MAX_OUTPUT_TOKENS, MODEL

logger = logging.getLogger(__name__)


class QueryAnalyzer:
    """
    setup llm client, accepts query and returns the output
    """
    def __init__(
        self,
        system_prompt: str,
        api_key: Optional[str] = None,
        model: str = MODEL,
        temperature: float = TEMPERATURE,
        max_output_tokens: int = MAX_OUTPUT_TOKENS,
        api_url: str = API_URL,
        strict_json: bool = True,
        use_schema_validation: bool = True,
    ):
        """
        Initialize the QueryAnalyzer.

        Args:
            system_prompt: System prompt to use for all queries
            api_key: API key. If None, will read from GROQ_API_KEY env var
            model: Model to use for analysis
            temperature: Temperature for LLM responses (0.0 to 2.0)
            max_output_tokens: Maximum tokens in response
            api_url: Base URL for the API endpoint
            strict_json: Whether to enforce strict JSON parsing
            use_schema_validation: Whether to use schema validation
        """

        self.prompt_manager = PromptManager(system_prompt)
        self.llm_client = LLMClient(api_key, api_url)
        self.response_parser = ResponseParser(strict_json, use_schema_validation)

        # Public configuration
        self.model = model
        self.temperature = temperature
        self.max_output_tokens = max(1, max_output_tokens)

    def analyze_query(
        self,
        query: str,
        context: Optional[Dict[str, Any]] = None,
        required_fields: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        Analyze a query using the LLM.

        Args:
            query: The query string to analyze
            context: Optional context to include in the prompt
            required_fields: Optional list of required fields to validate

        Returns:
            Dict containing the parsed and validated JSON response

        Raises:
            ValueError: If query is empty or response is invalid
            ConnectionError: If API request fails
            json.JSONDecodeError: If response is not valid JSON (in strict mode)
            Exception: For other unexpected errors
        """
        try:
            messages = self.prompt_manager.get_messages(query, context)

            raw_response = self.llm_client.send_request(
                messages=messages,
                model=self.model,
                temperature=self.temperature,
                max_tokens=self.max_output_tokens,
            )

            parsed_response = self.response_parser.parse_response(raw_response)

            # Validate required fields if specified
            if required_fields:
                if not self.response_parser.validate_required_fields(
                    parsed_response, required_fields
                ):
                    logger.warning(
                        "Response missing required fields, but continuing..."
                    )

            return parsed_response

        except (ValueError, json.JSONDecodeError, ConnectionError):
            # Re-raise expected exceptions
            raise
        except Exception as e:
            # Handle unexpected errors
            error_msg = f"Failed to analyze query: {str(e)}"
            logger.error(error_msg)
            raise Exception(error_msg) from e

    def update_system_prompt(self, new_prompt: str) -> None:
        """
        Update the system prompt.
        """
        self.prompt_manager.update_system_prompt(new_prompt)

    def __repr__(self) -> str:
        return f"QueryAnalyzer(model={self.model}, temperature={self.temperature})"

    def __str__(self) -> str:
        return f"QueryAnalyzer using {self.model}"

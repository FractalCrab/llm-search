import json
import re
import logging
from typing import Dict, Any, List
from validator import SchemaValidator

logger = logging.getLogger(__name__)


class ResponseParser:
    """
    Handles parsing and validation of LLM responses.
    """

    def __init__(self, strict_json: bool = True, use_schema_validation: bool = True):
        """
        Initialize the ResponseParser.
        """
        self.strict_json = strict_json
        self.use_schema_validation = use_schema_validation

    def parse_response(self, raw_response: str) -> Dict[str, Any]:
        """
        Parse the raw LLM response into a structured format.

        Args:
            raw_response: The raw response string from the LLM

        Returns:
            Parsed and optionally validated response as a dictionary

        Raises:
            ValueError: If response is empty
            json.JSONDecodeError: If JSON parsing fails
        """
        if not raw_response or not raw_response.strip():
            raise ValueError("Response cannot be empty")

        cleaned_response = raw_response.strip()
        logger.debug(f"Parsing response: {cleaned_response}")

        try:
            parsed_data = self._parse_json(cleaned_response)
        except json.JSONDecodeError as e:
            if self.strict_json:
                logger.error(f"Failed to parse JSON: {e}")
                logger.error(f"Raw response: {cleaned_response}")
                raise json.JSONDecodeError(
                    f"Invalid JSON in LLM response: {e}", cleaned_response, e.pos
                )
            else:
                # Fallback for non-strict parsing
                parsed_data = self._extract_json_from_text(cleaned_response)

        if self.use_schema_validation:
            return SchemaValidator.validate_response(parsed_data)

        return parsed_data

    def _parse_json(self, text: str) -> Dict[str, Any]:
        """
        Parse JSON from text.

        Args:
            text: Text containing JSON

        Returns:
            Parsed JSON object

        Raises:
            json.JSONDecodeError: If parsing fails
        """
        return json.loads(text)

    def _extract_json_from_text(self, text: str) -> Dict[str, Any]:
        """
        Attempt to extract JSON from mixed text content.

        Args:
            text: Text that may contain JSON

        Returns:
            Extracted JSON object or fallback structure
        """

        json_pattern = r"\{[^{}]*\}"
        matches = re.findall(json_pattern, text, re.DOTALL)

        for match in matches:
            try:
                return json.loads(match)
            except json.JSONDecodeError:
                continue

        logger.warning("Could not extract valid JSON, creating fallback response")
        return {
            "intent": "other",
            "summary": text[:200] + "..." if len(text) > 200 else text,
        }

    def validate_required_fields(
        self, parsed_data: Dict[str, Any], required_fields: List[str]
    ) -> bool:
        """
        Validate that required fields are present in parsed data.

        Args:
            parsed_data: The parsed response data
            required_fields: List of required field names

        Returns:
            True if all required fields are present
        """
        missing_fields = [
            field for field in required_fields if field not in parsed_data
        ]

        if missing_fields:
            logger.warning(f"Missing required fields: {missing_fields}")
            return False

        return True

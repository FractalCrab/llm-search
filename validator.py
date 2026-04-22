import logging
from typing import Dict, Any
from pydantic import ValidationError

logger = logging.getLogger(__name__)


class SchemaValidator:
    """
    validates llm response against pydantic schema

    reference: pydantic.dev/articles/llm-intro
    """
    @staticmethod
    def validate_response(parsed_obj: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate the parsed response against the appropriate schema.
        Args:
            parsed_obj: The parsed JSON object from LLM response
        Returns:
            Dict containing the validated response
        """
        from schema import SCHEMA_BY_INTENT, Other

        intent = parsed_obj.get("intent")
        # Handle case where intent is None or not a string
        if not intent or not isinstance(intent, str):
            logger.warning(f"Invalid or missing intent: {intent}, using fallback")
            model_obj = Other(
                intent="other",
                summary=parsed_obj.get(
                    "summary", "User intent is unclear or not supported."
                ),
            )
            return model_obj.model_dump()
        Schema = SCHEMA_BY_INTENT.get(intent)
        if Schema is None:
            logger.info(f"No schema found for intent: {intent}, using fallback")
            model_obj = Other(
                intent="other",
                summary=parsed_obj.get(
                    "summary", "User intent is unclear or not supported."
                ),
            )
            return model_obj.model_dump()
        try:
            # Strict validation
            model_obj = Schema(**parsed_obj)
            logger.info("Successfully validated against schema")

            if intent == "malicious":
                threat_type = parsed_obj.get("threat_type", "unknown")
                risk_level = parsed_obj.get("risk_level", "unknown")
                logger.warning(
                    f"[SECURITY ALERT]: Malicious content detected - Type: {threat_type}, Risk: {risk_level}"
                )

            return model_obj.model_dump()
        except ValidationError as ve:
            logger.warning(f"Schema validation failed; attempting minimal repair: {ve}")

            model_obj = Other(
                intent="other",
                summary=parsed_obj.get(
                    "summary", "Schema validation failed - using fallback."
                ),
            )
            return model_obj.model_dump()

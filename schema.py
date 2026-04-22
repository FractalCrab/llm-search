from typing import Optional, Dict, Literal, Any
from pydantic import BaseModel, Field, ConfigDict


Intent = Literal[
    "product_search", "how_to", "trend_research", "travel_search", "other", "malicious"
]

class OrderedBase(BaseModel):
    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True, validate_assignment=True
    )

class ProductSearch(OrderedBase):
    intent: Literal["product_search"] = "product_search"
    category: str = Field(..., min_length=1, description="Product category being searched")
    filters: Dict[str, Any] = Field(default_factory=dict, description="Search filters")
    summary: str = Field(..., min_length=1, description="Summary of the search request")

class HowTo(OrderedBase):
    intent: Literal["how_to"] = "how_to"
    topic: str = Field(..., min_length=1, description="The topic for the how-to request")
    context: Optional[str] = Field(None, description="Additional context for the topic")
    summary: str = Field(..., min_length=1, description="Summary of the how-to request")

class TrendResearch(OrderedBase):
    intent: Literal["trend_research"] = "trend_research"
    topic: str = Field(..., min_length=1, description="Topic for trend research")
    timeframe: Optional[str] = Field(None, description="Time period for trend analysis")
    summary: str = Field(..., min_length=1, description="Summary of the trend research request")

class TravelSearch(OrderedBase):
    intent: Literal["travel_search"] = "travel_search"
    departure_city: Optional[str] = Field(None, description="City of departure")
    destination_city: Optional[str] = Field(None, description="Destination city")
    date_range: Optional[str] = Field(None, description="Travel date range")
    summary: str = Field(..., min_length=1, description="Summary of the travel search request")

class Malicious(OrderedBase):
    intent: Literal["malicious"] = "malicious"
    threat_type: str = Field(..., min_length=1, description="Type of malicious content (e.g., prompt_injection, hate_speech, harassment, spam)")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score for malicious classification")
    detected_patterns: list[str] = Field(default_factory=list, description="List of detected malicious patterns or indicators")
    risk_level: Literal["low", "medium", "high", "critical"] = Field(..., description="Risk level assessment")
    summary: str = Field(..., min_length=1, description="Summary of the malicious content detected")
    mitigation_action: Optional[str] = Field(None, description="Recommended action to handle the malicious content")

class Other(OrderedBase):
    intent: Literal["other"] = "other"
    summary: str = Field(..., min_length=1, description="Summary of the request")

class GeneralSearch(OrderedBase):
    intent: Literal["general_search"] = "general_search"
    query: str = Field(..., min_length=1, description="The exact user query to look up")
    summary: str = Field(..., min_length=1, description="Summary of the lookup request")

SCHEMA_BY_INTENT = {
    "product_search": ProductSearch,
    "how_to": HowTo,
    "trend_research": TrendResearch,
    "travel_search": TravelSearch,
    "general_search": GeneralSearch,
    "malicious": Malicious,
    "other": Other,
}

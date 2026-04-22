# LLM Search Query Analyzer

A Python-based query analyzer that uses LLMs to intelligently classify and structure user search queries into specific intent categories.

## Overview

This project analyzes free-text user queries and classifies them into different search intents (product search, how-to, travel, trends, etc.) using LLM-powered structured output. It validates the responses against Pydantic schemas to ensure type-safe, consistent results.

## Features

- **Multiple Intent Classification**: Automatically detects and classifies queries into 7 different intent types:
  - `product_search` - Shopping and product comparison queries
  - `how_to` - Procedural and instructional queries
  - `trend_research` - Trend analysis and top lists
  - `travel_search` - Travel routing and planning
  - `general_search` - Factual lookups and local POI queries
  - `malicious` - Harmful content detection
  - `other` - Catch-all for ambiguous queries

- **Structured Output**: Returns validated JSON responses with intent-specific fields
- **Schema Validation**: Uses Pydantic models to ensure type safety and consistency
- **Configurable LLM Backend**: Works with OpenAI-compatible APIs (currently configured for Groq)
- **Comprehensive Logging**: Built-in logging for debugging and monitoring

## Installation

### Prerequisites

- Python 3.12 or higher (should work with 3.10+)
- A Groq API key (set as `GROQ_API_KEY` environment variable)

### Setup

1. Clone the repository:
```bash
git clone git@github.com:FractalCrab/llm-search.git
cd llm-search
```

2. Install dependencies:

**Using pip:**
```bash
pip install -r requirements.txt
```

**Using uv (recommended):**
```bash
uv sync
```

3. Set your API key:
```bash
export GROQ_API_KEY='your-api-key-here'
```

## Usage

### Command Line

Run the interactive analyzer:

**Using Python:**
```bash
python main.py
```

**Using uv:**
```bash
uv run main.py
```

Enter your query when prompted:

```
Enter a query: Best electric bikes for hills under £2000
Result: {
    "intent": "product_search",
    "category": "electric bikes",
    "filters": {
        "price": "<GBP2000",
        "feature": "hills"
    },
    "summary": "User is looking for electric bikes for hills costing less than £2000."
}
```

### Programmatic Usage

```python
from query_analyzer import QueryAnalyzer
from config import SYSTEM_PROMPT

# Initialize the analyzer
analyzer = QueryAnalyzer(SYSTEM_PROMPT)

# Analyze a query
result = analyzer.analyze_query("What is quantum entanglement?")
print(result)
# Output: {
#     "intent": "general_search",
#     "query": "What is quantum entanglement?",
#     "summary": "User is asking for a definition or explanation of a specific concept."
# }
```

## Configuration

Modify `config.py` to customize:

- `API_URL`: LLM API endpoint (default: Groq)
- `MODEL`: Model to use (default: llama-3.3-70b-versatile)
- `TEMPERATURE`: Response randomness (default: 0.0)
- `MAX_OUTPUT_TOKENS`: Maximum response length (default: 250)
- `SYSTEM_PROMPT`: The comprehensive prompt defining intent classification rules

## Project Structure

```
.
├── main.py              # Entry point - driver code to accept query and print output
├── query_analyzer.py    # QueryAnalyzer class - takes in query and returns structured output
├── llm.py              # LLMClient and PromptManager classes
├── parser.py           # ResponseParser class - handles JSON response from LLM API
├── schema.py           # Pydantic schemas for each intent
├── validator.py        # Schema validation logic
├── config.py           # Configuration variables and system prompt
├── logger.py           # Logging setup
└── requirements.txt    # Python dependencies
```

## Example Queries

| Query | Intent | Key Fields |
|-------|--------|-----------|
| "Best headphones under £200" | `product_search` | category: "headphones", filters: {"price": "<GBP200"} |
| "How to set up iCloud" | `how_to` | topic: "set up iCloud" |
| "Flights from London to Lisbon in early September" | `travel_search` | departure_city: "London", destination_city: "Lisbon" |
| "What time does trader joe's open" | `general_search` | query: "what time does trader joe's open" |
| "Top AI trends to watch in 2024" | `trend_research` | topic: "AI trends to watch", timeframe: "2024" |

## Technical Details

- Uses **Pydantic** for schema validation to make the output from LLM more reliable
- Uses **uv** for dependency management
- Uses **Groq** API via the OpenAI client for LLM inference
- Current setup uses synchronous requests for simplicity (async client considered but deemed overkill)

## Dependencies

- `openai>=1.99.9` - OpenAI client library
- `pydantic-ai-slim[openai]>=0.7.2` - Pydantic AI integration
- `prompt-toolkit>=3.0.51` - Command line interface
- `rich>=14.1.0` - Terminal formatting
- `typer>=0.16.0` - CLI framework

## License

MIT

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

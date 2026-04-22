import json
from query_analyzer import QueryAnalyzer
from logger import setup_logging

# Ensure logging is setup
setup_logging()


if __name__ == "__main__":
    from config import SYSTEM_PROMPT
    # from pprint import pprint

    try:
        analyzer = QueryAnalyzer(SYSTEM_PROMPT)
        query = input("Enter a query: ")
        result = analyzer.analyze_query(query)
        result = json.dumps(result, indent=4)
        print(f"Result: {result}")

    except Exception as e:
        print(f"Error: {e}")

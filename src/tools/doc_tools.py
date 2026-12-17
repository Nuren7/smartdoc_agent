def calculate_reading_time(text: str) -> str:

    word_count = len(text.split())

    minutes = max(0.1, round(word_count / 200, 1))

    return f"Estimated reading time is {minutes} minutes ({word_count} words)"


def search_keyword_count(text: str, keyword: str) -> str:

    text_lower = text.lower()
    keyword_lower = keyword.lower()

    count = text_lower.count(keyword_lower)

    return f"The keyword '{keyword}' appears {count} times in the document."


AVAILABLE_TOOLS = {
    "calculate_reading_time": calculate_reading_time,
    "search_keyword_count": search_keyword_count,
}


TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "calculate_reading_time",
            "description": "Calculates the estimated reading time of a given text based on an average reading speed of 200 words per minute.",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "The text for which to calculate the reading time.",
                    }
                },
                "required": ["text"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_keyword_count",
            "description": "Counts the occurrences of a specified keyword in a given text, ignoring case sensitivity.",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "The text in which to search for the keyword.",
                    },
                    "keyword": {
                        "type": "string",
                        "description": "The keyword to count within the text.",
                    }
                },
                "required": ["text", "keyword"],
            },
        },
    },
]

import json
from groq import Groq

from src.config import settings
from src.tools import doc_tools

client = Groq(api_key=settings.GROQ_API_KEY)


def generate_summary(text: str) -> str:
    response = client.chat.completions.create(
        model=settings.GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": "Summarize the following document in 2-3 clear sentences.",
            },
            {"role": "user", "content": text},
        ],
    )
    return response.choices[0].message.content or ""


def analyze_sentiment(text: str) -> str:
    response = client.chat.completions.create(
        model=settings.GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "Analyze the sentiment of the following text. "
                    "Respond with ONLY one single word: Positive, Negative, or Neutral. "
                    "Do not include punctuation, explanations, or any other text."
                ),
            },
            {"role": "user", "content": text},
        ],
    )
    
    ai_sentiment = response.choices[0].message.content
    return ai_sentiment.strip() if ai_sentiment else ""

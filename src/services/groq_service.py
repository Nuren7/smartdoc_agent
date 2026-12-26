import json
from typing import TypedDict, cast


from groq import Groq
from groq.types.chat import ChatCompletionMessageParam, ChatCompletionToolParam

from src.config import settings
from src.tools import doc_tools

client = Groq(api_key=settings.GROQ_API_KEY)


class AIQueryResult(TypedDict):
    answer: str
    model_used: str
    tokens_used: int
    tools_called: list[str]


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


def answer_question(
    document_content: str, prompt: str
) -> AIQueryResult:
    messages: list[ChatCompletionMessageParam] = [
        {
            "role": "system",
            "content": f"You are a helpful assistant. Answer questions based on this document:\n\n{document_content}",
        },
        {"role": "user", "content": prompt},
    ]

    tools_called = []

    response = client.chat.completions.create(
        model=settings.GROQ_MODEL,
        messages=messages,
        tools=cast(list[ChatCompletionToolParam], doc_tools.TOOLS_SCHEMA),
        tool_choice="auto",
    )

    response_message = response.choices[0].message
    total_tokens = response.usage.total_tokens if response.usage else 0

    if response_message.tool_calls:
        messages.append(cast(ChatCompletionMessageParam, response_message))

        for tool_call in response_message.tool_calls:
            func_name = tool_call.function.name
            func_args = json.loads(tool_call.function.arguments)

            tools_called.append(func_name)

            tool_function = doc_tools.AVAILABLE_TOOLS[func_name]
            tool_result = tool_function(**func_args)

            messages.append(
                cast(
                    ChatCompletionMessageParam,
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "name": func_name,
                        "content": str(tool_result),
                    },
                )
            )

        second_response = client.chat.completions.create(
            model=settings.GROQ_MODEL, messages=messages
        )

        final_answer = second_response.choices[0].message.content or ""
        total_tokens += (
            second_response.usage.total_tokens if second_response.usage else 0
        )
    else:
        final_answer = response_message.content or ""

    return {
        "answer": final_answer,
        "model_used": settings.GROQ_MODEL,
        "tokens_used": total_tokens,
        "tools_called": tools_called,
    }


from openai import OpenAI, APIStatusError

from app.config import GROQ_API_KEY, GROQ_MODEL


if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing from .env")


client = OpenAI(
    api_key=GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1",
    timeout=120.0,
    max_retries=2
)


TPM_SAFE_BUDGET = 7600
MIN_COMPLETION_TOKENS = 1024
MAX_COMPLETION_TOKENS = 4096


def generate_response(
    prompt: str,
    json_mode: bool = False,
    max_tokens: int | None = None
) -> str:

    estimated_input_tokens = (len(prompt) + 2) // 3

    available_tokens = (
        TPM_SAFE_BUDGET - estimated_input_tokens
    )

    requested_completion = (
        max_tokens
        if max_tokens is not None
        else MAX_COMPLETION_TOKENS
    )

    completion_tokens = min(
        requested_completion,
        MAX_COMPLETION_TOKENS,
        available_tokens
    )

    if completion_tokens < MIN_COMPLETION_TOKENS:
        raise ValueError(
            "Prompt is too large for the available token budget. "
            f"Estimated input: {estimated_input_tokens} tokens."
        )

    print(
        "[LLM REQUEST] "
        f"Model: {GROQ_MODEL} | "
        f"Estimated input: {estimated_input_tokens} | "
        f"Completion budget: {completion_tokens}"
    )

    request_options = {
        "model": GROQ_MODEL,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are an intelligent AI assistant "
                    "specializing in software engineering."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "max_completion_tokens": completion_tokens,
        "reasoning_effort": "low"
    }

    if json_mode:
        request_options["response_format"] = {
            "type": "json_object"
        }

    try:
        response = client.chat.completions.create(
            **request_options
        )

        choice = response.choices[0]

        if choice.finish_reason == "length":
            raise RuntimeError(
                "Groq stopped generation because the completion "
                "token limit was reached. Increase the available "
                "completion budget or reduce the requested output."
            )

        content = choice.message.content or ""

        if not content.strip():
            raise RuntimeError(
                "Groq returned an empty response."
            )

        return content

    except APIStatusError as error:
        raise RuntimeError(
            f"Groq API error {error.status_code}: {error.body}. "
            f"Estimated input: {estimated_input_tokens}; "
            f"completion budget: {completion_tokens}."
        ) from error

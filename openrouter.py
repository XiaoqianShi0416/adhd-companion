import logging

import requests


DEFAULT_BASE_URL = "https://openrouter.ai/api/v1"
DEFAULT_MODEL = "openrouter/free"

logger = logging.getLogger(__name__)

HTTP_MESSAGES = {
    400: "Check the model and request settings.",
    401: "Check that AI_API_KEY is an active OpenRouter key.",
    402: "Check your OpenRouter balance and the key's spending limit.",
    403: "The request was blocked. Check your OpenRouter account and privacy settings.",
    404: "Check AI_BASE_URL, AI_MODEL, and your OpenRouter privacy settings.",
    429: "The free model or your account is rate-limited. Try again later.",
    502: "The model provider did not respond successfully. Try again.",
    503: "No model provider is available for this request. Try again later.",
}


class OpenRouterError(RuntimeError):
    """An error message suitable for the app and deployment logs."""


def request_reply(api_key, base_url, model, system_instruction, history):
    try:
        return _request_reply(api_key, base_url, model, system_instruction, history)
    except OpenRouterError as exc:
        logger.warning("%s", exc)
        raise


def _request_reply(api_key, base_url, model, system_instruction, history):
    messages = [{"role": "system", "content": system_instruction}, *history]
    try:
        response = requests.post(
            f"{base_url.rstrip('/')}/chat/completions",
            headers={"Authorization": f"Bearer {api_key}"},
            json={"model": model, "messages": messages, "max_tokens": 2048},
            timeout=45,
        )
    except requests.Timeout as exc:
        raise OpenRouterError("OpenRouter request timed out. Try again.") from exc
    except requests.RequestException as exc:
        raise OpenRouterError(
            "Could not connect to OpenRouter. Check AI_BASE_URL and try again."
        ) from exc

    if not response.ok:
        status = response.status_code
        message = HTTP_MESSAGES.get(status, "OpenRouter rejected the request. Try again.")
        raise OpenRouterError(f"OpenRouter HTTP {status}. {message}")

    try:
        payload = response.json()
        choice = payload["choices"][0]
        finish_reason = choice.get("finish_reason")
        content = choice["message"]["content"]
    except (AttributeError, KeyError, IndexError, TypeError, ValueError) as exc:
        raise OpenRouterError("OpenRouter returned an unreadable reply. Try again.") from exc

    if finish_reason == "error":
        raise OpenRouterError("The model provider interrupted its reply. Try again.")

    if not isinstance(content, str) or not content.strip():
        if finish_reason == "length":
            raise OpenRouterError(
                "The model used its response budget before producing a reply. Try again."
            )
        raise OpenRouterError("OpenRouter returned an empty reply. Try again.")

    return content

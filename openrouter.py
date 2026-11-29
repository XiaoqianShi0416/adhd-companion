import requests


DEFAULT_BASE_URL = "https://openrouter.ai/api/v1"
DEFAULT_MODEL = "openrouter/free"


def request_reply(api_key, base_url, model, system_instruction, history):
    messages = [{"role": "system", "content": system_instruction}, *history]
    response = requests.post(
        f"{base_url.rstrip('/')}/chat/completions",
        headers={"Authorization": f"Bearer {api_key}"},
        json={"model": model, "messages": messages, "max_tokens": 512},
        timeout=45,
    )
    response.raise_for_status()

    try:
        choice = response.json()["choices"][0]
        content = choice["message"]["content"]
        if choice.get("finish_reason") == "error":
            raise ValueError("The model interrupted the response.")
    except (KeyError, IndexError, TypeError) as exc:
        raise ValueError("The model returned an unexpected response.") from exc

    if not isinstance(content, str) or not content.strip():
        raise ValueError("The model returned an empty response.")

    return content

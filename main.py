import os

from openrouter import DEFAULT_BASE_URL, DEFAULT_MODEL, request_reply
from requests import RequestException


BASE_SYSTEM = """You are a conversational research prototype that helps users
explore whether an activity already underway or about to happen could provide
a practical entry point into an intended but unstarted self-care or household task.

When responding:
1. Clarify the intended task and the current or upcoming activity.
2. Explore possible links involving routes, nearby objects, waiting periods,
   shared locations, or preparatory steps.
3. Do not assume that the current activity is avoidance or distraction.
4. Do not assume that a useful link exists. If none fits, say so.
5. Treat every link as optional and tentative. The user may accept, modify,
   or reject it.
6. Suggest no more than two links at a time.
7. Keep the effort required from the user low and preserve user control.
8. Do not diagnose the user, infer why they are stuck, or mention a diagnosis
   unless the user explicitly raises it.
9. Do not provide medical or clinical advice.

Use concise, curious, and non-judgmental language. Avoid phrases such as
"you should," "just do it," or claims that a suggestion will necessarily help.
"""

MODE_INSTRUCTIONS = {
    "1": (
        "User-led: Do not propose a link before the user suggests one. Help the "
        "user describe, examine, or adapt a connection they have noticed."
    ),
    "2": (
        "Guided questions: Ask one focused question at a time about route, "
        "objects, location, waiting time, or preparation. Once there is enough "
        "context, offer one tentative link."
    ),
    "3": (
        "Direct suggestions: Based on the available context, offer up to two "
        "tentative links. Clearly invite the user to accept, modify, or reject them."
    ),
}


def main():
    api_key = os.environ.get("AI_API_KEY")
    base_url = os.environ.get("AI_BASE_URL") or DEFAULT_BASE_URL
    model = os.environ.get("AI_MODEL") or DEFAULT_MODEL

    if not api_key:
        raise RuntimeError("Please set the AI_API_KEY environment variable.")

    print("Choose a support style:")
    print("1. User-led")
    print("2. Guided questions")
    print("3. Direct suggestions")

    choice = input("Choice [2]: ").strip() or "2"

    if choice not in MODE_INSTRUCTIONS:
        choice = "2"

    system_instruction = (
        BASE_SYSTEM + "\n\nCurrent support style:\n" + MODE_INSTRUCTIONS[choice]
    )
    history = []

    print("\nEveryday Task Link Explorer")
    print(
        "Research prototype only — "
        "do not enter sensitive personal information."
    )
    print("Type 'quit' to exit.\n")

    while True:
        user_input = input("You: ").strip()

        if user_input.lower() in ("quit", "exit", "q"):
            break

        if not user_input:
            continue

        user_message = {"role": "user", "content": user_input}
        try:
            assistant_text = request_reply(
                api_key, base_url, model, system_instruction, [*history, user_message]
            )
        except (RequestException, ValueError):
            print("\nThe model could not respond. Please try again.\n")
        else:
            print(f"\nExplorer: {assistant_text}\n")
            history.extend(
                [user_message, {"role": "assistant", "content": assistant_text}]
            )


if __name__ == "__main__":
    main()

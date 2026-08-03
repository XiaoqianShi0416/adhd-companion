import os

import streamlit as st
from google import genai
from google.genai import types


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
    "User-led": (
        "Do not propose a link before the user suggests one. Help the user "
        "describe, examine, or adapt a connection they have noticed."
    ),
    "Guided questions": (
        "Ask one focused question at a time about route, objects, location, "
        "waiting time, or preparation. Once there is enough context, offer "
        "one tentative link."
    ),
    "Direct suggestions": (
        "Based on the available context, offer up to two tentative links "
        "without requiring a long question sequence. Clearly invite the user "
        "to accept, modify, or reject them."
    ),
}


def get_api_key():
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key:
        return api_key

    try:
        return st.secrets.get("GEMINI_API_KEY")
    except FileNotFoundError:
        return None


st.set_page_config(
    page_title="Everyday Task Link Explorer",
    page_icon="🌱",
)

st.title("🌱 Everyday Task Link Explorer")

st.caption(
    "A conversational research prototype exploring whether an ongoing or "
    "upcoming activity can help another task begin."
)

st.info(
    "Research prototype only — not clinical advice. Please do not enter names, "
    "diagnoses, or other sensitive personal information. Messages are sent to "
    "Gemini to generate a response."
)

initiative = st.sidebar.selectbox(
    "Support style",
    list(MODE_INSTRUCTIONS),
    help="Choose how actively the prototype should help identify possible links.",
)

api_key = get_api_key()

if not api_key:
    st.error(
        "Please set GEMINI_API_KEY in Streamlit secrets or the environment."
    )
    st.stop()

if "client" not in st.session_state:
    st.session_state.client = genai.Client(api_key=api_key)

if (
    "chat" not in st.session_state
    or st.session_state.get("initiative") != initiative
):
    system_instruction = (
        BASE_SYSTEM
        + "\n\nCurrent support style:\n"
        + MODE_INSTRUCTIONS[initiative]
    )

    st.session_state.chat = st.session_state.client.chats.create(
        model="gemini-2.5-flash-lite",
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            max_output_tokens=512,
        ),
    )

    st.session_state.history = []
    st.session_state.initiative = initiative

for message in st.session_state.history:
    with st.chat_message(message["role"]):
        st.write(message["content"])

if user_input := st.chat_input(
    "What would you like to start, and what are you doing or about to do?"
):
    st.session_state.history.append(
        {
            "role": "user",
            "content": user_input,
        }
    )

    with st.chat_message("user"):
        st.write(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = st.session_state.chat.send_message(user_input)
                assistant_text = response.text
                st.write(assistant_text)
            except Exception:
                assistant_text = None
                st.error("The model could not respond. Please try again.")

    if assistant_text:
        st.session_state.history.append(
            {
                "role": "assistant",
                "content": assistant_text,
            }
        )

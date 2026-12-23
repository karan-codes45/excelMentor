import os

import groq
import streamlit as st

from config import GROQ_MODEL  # also loads .env
from db import log_chat
from rag import build_messages, resources, stream_answer

st.set_page_config(page_title="ExcelMentor", page_icon="📊")

if not os.getenv("GROQ_API_KEY"):
    try:  # Streamlit Cloud secrets
        os.environ["GROQ_API_KEY"] = st.secrets["GROQ_API_KEY"]
    except Exception:
        st.error("Add GROQ_API_KEY to your .env file or app secrets.")
        st.stop()

with st.spinner("Getting ready..."):
    st.cache_resource(resources)()

LEVELS = {
    "Beginner": "The learner is a beginner. Use simple words and small steps.",
    "Intermediate": "The learner knows the basics. Be practical and concise.",
    "Advanced": "The learner is advanced. Focus on efficient methods and edge cases.",
}
STARTERS = {
    "🔍 Lookups": "How do I use XLOOKUP with an example?",
    "📊 PivotTables": "Create a PivotTable step by step",
    "🧹 Data cleaning": "How do I clean messy data in Excel?",
    "🛠️ Fix an error": "Why am I getting #N/A and how do I fix it?",
}
FOLLOW_UPS = {
    "💡 Another example": "Give another example",
    "🐣 Explain simpler": "Explain that more simply",
    "✍️ Practice task": "Give one practice task",
}

state = st.session_state
state.setdefault("messages", [])
state.setdefault("pending", None)


def ask(text: str) -> None:
    state.pending = text


def clear() -> None:
    state.messages = []
    state.pending = None


with st.sidebar:
    st.header("⚙️ Your settings")
    level = st.radio("Your level", list(LEVELS))

    st.subheader("🎯 Quiz me")
    topic = st.selectbox("Topic", ["Formulas", "Lookups", "PivotTables", "Charts",
                                   "Power Query", "DAX", "VBA", "Shortcuts"])
    st.button("Start quiz", use_container_width=True, on_click=ask,
              args=(f"Quiz me on {topic}. Ask one multiple-choice question with "
                    "options A to D and wait for my answer before revealing it.",))

    st.subheader("🛠️ Formula doctor")
    formula = st.text_input("Paste a formula", placeholder="=VLOOKUP(A2,B:C,2)")
    st.button("Check formula", use_container_width=True, disabled=not formula,
              on_click=ask,
              args=(f"Explain this Excel formula, find mistakes and fix it: `{formula}`",))

    st.divider()
    if state.messages:
        notes = "\n\n".join(
            f"**{'You' if m['role'] == 'user' else 'ExcelMentor'}:** {m['content']}"
            for m in state.messages)
        st.download_button("⬇️ Save my notes", notes, "excel_notes.md",
                           use_container_width=True)
    st.button("🗑️ Clear chat", use_container_width=True, on_click=clear)

st.title("📊 ExcelMentor")
st.caption("Learn Excel by asking, practising and fixing formulas.")

typed = st.chat_input("Ask an Excel question or answer the quiz")
question = typed or state.pending
state.pending = None

if not state.messages and not question:
    st.markdown("#### What do you want to learn today?")
    columns = st.columns(2)
    for i, (label, prompt) in enumerate(STARTERS.items()):
        columns[i % 2].button(label, use_container_width=True,
                              on_click=ask, args=(prompt,))

for message in state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if question:
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        try:
            messages, score = build_messages(question, state.messages)
            messages[0]["content"] += "\n\n" + LEVELS[level]
            answer = st.write_stream(stream_answer(messages))
        except groq.RateLimitError:
            st.warning("Too many requests right now. Please wait a minute and try again.")
            st.stop()
        except groq.AuthenticationError:
            st.error("The API key was rejected. Check GROQ_API_KEY.")
            st.stop()
        except groq.APIError as error:
            st.error(f"Could not get an answer from {GROQ_MODEL}: {error}")
            st.stop()
    state.messages += [{"role": "user", "content": question},
                       {"role": "assistant", "content": answer}]
    log_chat(question, answer, score)
    st.rerun()  # refresh the sidebar notes and follow-up buttons

if state.messages:
    for column, (label, prompt) in zip(st.columns(3), FOLLOW_UPS.items()):
        column.button(label, use_container_width=True, on_click=ask, args=(prompt,))

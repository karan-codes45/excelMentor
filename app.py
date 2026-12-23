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

st.title("📊 ExcelMentor")
st.caption("Ask anything about Excel: formulas, PivotTables, Power Query, VBA and more.")

st.session_state.setdefault("messages", [])
EXAMPLES = ["How do I use XLOOKUP?", "Create a PivotTable step by step",
            "Why am I getting #N/A?", "How do I clean messy data?"]

picked = None
with st.sidebar:
    st.subheader("Try asking")
    for example in EXAMPLES:
        if st.button(example, use_container_width=True):
            picked = example
    if st.button("Clear chat", type="primary", use_container_width=True):
        st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

question = st.chat_input("Ask an Excel question") or picked
if question:
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        try:
            messages, score = build_messages(question, st.session_state.messages)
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
    st.session_state.messages += [{"role": "user", "content": question},
                                  {"role": "assistant", "content": answer}]
    log_chat(question, answer, score)

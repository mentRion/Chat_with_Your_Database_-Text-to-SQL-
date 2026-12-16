import streamlit as st

from src.config import ANALYTICS_QUESTIONS
from src.components.result import render_assistant_response
from src.state import queue_prompt


def render_header():
    st.markdown('<h1 class="page-title">Ask your business database</h1>', unsafe_allow_html=True)
    st.markdown(
        '<p class="page-sub">Type a question about revenue, customers, tracks or sales reps. '
        "You get the answer, the data, and the SQL behind it.</p>",
        unsafe_allow_html=True,
    )


def render_sample_questions():
    st.markdown("**Start with a question**")
    left, right = st.columns(2)
    for i, q in enumerate(ANALYTICS_QUESTIONS):
        with (left if i % 2 == 0 else right):
            st.button(q, key=f"sample_{i}", on_click=queue_prompt, args=(q,), use_container_width=True)


def render_messages(messages: list):
    for idx, msg in enumerate(messages):
        with st.chat_message(msg["role"]):
            if msg["role"] == "user":
                st.markdown(msg["content"])
            else:
                render_assistant_response(msg["result"], idx)

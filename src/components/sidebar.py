import streamlit as st

from src.config import SCHEMA, GUARDRAIL_QUESTIONS
from src.state import queue_prompt, clear_messages


def render_sidebar():
    with st.sidebar:
        st.markdown('<div class="brand">DataPulse</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="brand-sub">Ask questions in plain English. Queries are read-only.</div>',
            unsafe_allow_html=True,
        )

        st.markdown("**Tables you can ask about**")
        st.markdown(
            '<ul class="schema">'
            + "".join(f"<li><b>{n}</b><small>{d}</small></li>" for n, d in SCHEMA)
            + "</ul>",
            unsafe_allow_html=True,
        )

        st.write("")
        with st.expander("Test the guardrails"):
            for i, q in enumerate(GUARDRAIL_QUESTIONS):
                st.button(q, key=f"guard_{i}", on_click=queue_prompt, args=(q,), use_container_width=True)

        if st.session_state.messages:
            st.write("")
            if st.button("Clear conversation", use_container_width=True):
                clear_messages()
                st.rerun()

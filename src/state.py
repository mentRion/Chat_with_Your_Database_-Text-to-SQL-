import streamlit as st


def init_state():
    st.session_state.setdefault("messages", [])
    st.session_state.setdefault("queued_prompt", None)


def queue_prompt(question: str):
    st.session_state.queued_prompt = question


def clear_messages():
    st.session_state.messages = []

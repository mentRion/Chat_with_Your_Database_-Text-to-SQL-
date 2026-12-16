import streamlit as st

from src.config import PAGE_TITLE, PAGE_ICON
from src.components.chat import render_header, render_sample_questions, render_messages
from src.components.result import render_assistant_response
from src.components.sidebar import render_sidebar
from src.components.styles import inject_styles
from src.sql_engine import TextToSQLAssistant
from src.state import init_state

st.set_page_config(
    page_title=PAGE_TITLE,
    page_icon=PAGE_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_styles()


@st.cache_resource
def get_assistant():
    return TextToSQLAssistant()


assistant = get_assistant()
init_state()

render_sidebar()
render_header()

if not st.session_state.messages:
    render_sample_questions()

render_messages(st.session_state.messages)

user_input = st.chat_input("Ask about revenue, customers, tracks, artists or sales reps")
prompt = st.session_state.queued_prompt or user_input
st.session_state.queued_prompt = None

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Finding the right tables, writing SQL, checking it is safe…"):
            result = assistant.ask(prompt)
        render_assistant_response(result, len(st.session_state.messages))

    st.session_state.messages.append({"role": "assistant", "result": result})

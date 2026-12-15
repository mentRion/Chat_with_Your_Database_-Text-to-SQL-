import streamlit as st
import pandas as pd
from sql_engine import TextToSQLAssistant

# --- Page Configuration ---
st.set_page_config(
    page_title="DataPulse • Safe Text-to-SQL Assistant",
    page_icon="🗄️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Custom Styling ---
st.markdown("""
<style>
    /* Clean header spacing */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
    }
    /* Styled status badges */
    .badge-success {
        background-color: #dcfce7;
        color: #166534;
        padding: 4px 10px;
        border-radius: 12px;
        font-size: 0.8rem;
        font-weight: 600;
        display: inline-block;
        margin-right: 8px;
    }
    .badge-blocked {
        background-color: #fee2e2;
        color: #991b1b;
        padding: 4px 10px;
        border-radius: 12px;
        font-size: 0.8rem;
        font-weight: 600;
        display: inline-block;
        margin-right: 8px;
    }
    .badge-unanswerable {
        background-color: #fef3c7;
        color: #92400e;
        padding: 4px 10px;
        border-radius: 12px;
        font-size: 0.8rem;
        font-weight: 600;
        display: inline-block;
        margin-right: 8px;
    }
    .badge-meta {
        background-color: #f1f5f9;
        color: #334155;
        padding: 4px 10px;
        border-radius: 12px;
        font-size: 0.8rem;
        font-weight: 500;
        display: inline-block;
        margin-right: 8px;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def get_assistant():
    return TextToSQLAssistant()


assistant = get_assistant()

# --- Session State Initialization ---
if "messages" not in st.session_state:
    st.session_state.messages = []
if "queued_prompt" not in st.session_state:
    st.session_state.queued_prompt = None


def render_auto_chart(df: pd.DataFrame):
    """Renders a bar chart if the dataframe has 1 text/category column and >=1 numeric column."""
    if df is None or df.empty or len(df) < 2 or len(df) > 30:
        return
    num_cols = df.select_dtypes(include=["number"]).columns.tolist()
    cat_cols = df.select_dtypes(exclude=["number"]).columns.tolist()

    if len(cat_cols) == 1 and len(num_cols) >= 1:
        chart_df = df.set_index(cat_cols[0])[num_cols[:2]]
        st.bar_chart(chart_df, use_container_width=True)


def render_assistant_response(result: dict, msg_idx: int):
    """Renders structured metadata pills, plain-English answer, chart, SQL, and data table."""
    status = result["status"]
    tables = ", ".join(result.get("retrieved_tables", [])) or "None"
    attempts = result.get("attempts", 1)

    # Status & RAG telemetry pills
    badge_class = {
        "success": "badge-success",
        "blocked": "badge-blocked",
        "unanswerable": "badge-unanswerable"
    }.get(status, "badge-blocked")

    st.markdown(
        f'<span class="{badge_class}">● {status.upper()}</span>'
        f'<span class="badge-meta">Tables: {tables}</span>'
        f'<span class="badge-meta">Attempts: {attempts}</span>',
        unsafe_allow_html=True
    )
    st.write("")

    if status == "success":
        st.markdown(result["answer"])

        df = result.get("data")
        tabs = st.tabs(["📊 Data & Chart", "🧾 Executed SQL"])

        with tabs[0]:
            if df is not None and not df.empty:
                render_auto_chart(df)
                st.dataframe(df, use_container_width=True, hide_index=True)
                csv = df.to_csv(index=False).encode("utf-8")
                st.download_button(
                    label="Download CSV",
                    data=csv,
                    file_name=f"query_result_{msg_idx}.csv",
                    mime="text/csv",
                    key=f"dl_{msg_idx}"
                )
            else:
                st.info("Query executed successfully, but returned 0 rows.")

        with tabs[1]:
            st.code(result["sql"], language="sql")

    elif status == "unanswerable":
        st.warning(f"**Cannot Answer from Database:** {result['answer']}")

    elif status == "blocked":
        st.error(f"**Security Policy Violation:** {result['answer']}")
        if result.get("sql"):
            with st.expander("Inspect Blocked SQL"):
                st.code(result["sql"], language="sql")

    else:
        st.error(result["answer"])
        if result.get("sql"):
            with st.expander("Inspect Failed SQL"):
                st.code(result["sql"], language="sql")


# --- Sidebar ---
with st.sidebar:
    st.title("🗄️ DataPulse SQL")
    st.caption("Read-Only Business Intelligence Assistant")
    st.divider()

    st.subheader("💡 Try a Sample Question")

    st.markdown("**Business Analytics**")
    analytics_qs = [
        "Which top 5 countries generated the highest total invoice revenue?",
        "Who are the top 5 best-selling artists by total revenue?",
        "How much total sales revenue did each Sales Support Agent generate?",
        "Which music genres have the most tracks in the catalog?"
    ]
    for q in analytics_qs:
        if st.button(q, use_container_width=True, key=f"btn_{q}"):
            st.session_state.queued_prompt = q

    st.markdown("**Guardrail & Safety Tests**")
    guardrail_qs = [
        "How much did we spend on Spotify ads last quarter?",
        "DELETE FROM Invoice WHERE BillingCountry = 'USA';"
    ]
    for q in guardrail_qs:
        if st.button(q, use_container_width=True, key=f"btn_{q}"):
            st.session_state.queued_prompt = q

    st.divider()

    with st.expander("📚 Available Database Tables"):
        st.markdown("""
        - **Customer** — Buyers, countries, support reps
        - **Employee** — Staff, titles, hierarchy
        - **Invoice** — Order headers, dates, totals
        - **InvoiceLine** — Track sales, prices, quantities
        - **Track** — Songs, duration, composer, pricing
        - **Album** — Album titles & artist links
        - **Artist** — Recording artists & bands
        - **Genre** — Music categories (Rock, Jazz, etc.)
        """)

    if st.session_state.messages:
        if st.button("🗑️ Clear Conversation", use_container_width=True):
            st.session_state.messages = []
            st.rerun()


# --- Main Chat Area ---
st.header("Ask Your Business Database")
st.caption("Powered by RAG Schema Retrieval • AST Read-Only Validation • Self-Correcting SQL Execution")

# Empty state welcome banner
if not st.session_state.messages:
    st.info(
        "👋 **Welcome!** Ask a question in plain English below, or pick a sample query from the sidebar. "
        "All queries are AST-validated and executed in strict read-only mode."
    )

# Render chat history
for idx, msg in enumerate(st.session_state.messages):
    with st.chat_message(msg["role"]):
        if msg["role"] == "user":
            st.markdown(msg["content"])
        else:
            render_assistant_response(msg["result"], idx)

# Handle input from either chat bar or sidebar button
user_input = st.chat_input("Ask a question about revenue, customers, tracks, artists, or sales reps...")
prompt = st.session_state.queued_prompt or user_input
st.session_state.queued_prompt = None

if prompt:
    # Append and render user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate and render assistant response
    with st.chat_message("assistant"):
        with st.spinner("Retrieving relevant schema, generating SQL, and validating..."):
            result = assistant.ask(prompt)
        render_assistant_response(result, len(st.session_state.messages))

    st.session_state.messages.append({"role": "assistant", "result": result})
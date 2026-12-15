import html

import altair as alt
import pandas as pd
import streamlit as st

from sql_engine import TextToSQLAssistant

# ──────────────────────────────────────────────────────────────
# Design tokens
# ──────────────────────────────────────────────────────────────
# Colors that stay legible on both light and dark themes. Neutrals are derived
# from the active theme's text color, so Streamlit's Light/Dark/System setting
# keeps working.
ACCENT = "#4C7DF0"
OK = "#2E9E73"
BLOCK = "#E5484D"
WARN = "#D9822B"

st.set_page_config(
    page_title="DataPulse · Ask your data",
    page_icon="🗄️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=swap');

:root {{
  --muted: color-mix(in srgb, currentColor 62%, transparent);
  --line: rgba(128, 128, 128, .28);
  --surface: rgba(128, 128, 128, .07);
  --accent: {ACCENT};
  --ok: {OK}; --block: {BLOCK}; --warn: {WARN};
}}

/* Type */
html, body, .stApp, .stMarkdown, p, label, button, input, textarea, li {{
  font-family: 'Schibsted Grotesk', system-ui, sans-serif;
}}
h1, h2, h3 {{ font-family: 'Schibsted Grotesk', system-ui, sans-serif; letter-spacing: -0.02em; }}
code, pre, .stCode, [data-testid="stCode"] * {{ font-family: 'IBM Plex Mono', ui-monospace, monospace !important; }}

/* Layout */
.block-container {{ max-width: 980px; padding-top: 2.5rem; padding-bottom: 6rem; }}
footer, #MainMenu {{ visibility: hidden; }}
[data-testid="stSidebar"] {{ border-right: 1px solid var(--line); }}
[data-testid="stSidebar"] .block-container {{ padding-top: 1.5rem; }}

/* Page header */
.page-title {{ font-size: 2.1rem; font-weight: 700; line-height: 1.15; margin: 0 0 .35rem 0; }}
.page-sub {{ color: var(--muted); font-size: 1.02rem; max-width: 60ch; margin: 0 0 1.75rem 0; }}

/* Brand in sidebar */
.brand {{ font-weight: 700; font-size: 1.15rem; margin-bottom: .15rem; }}
.brand-sub {{ color: var(--muted); font-size: .88rem; margin-bottom: 1.25rem; }}

/* Suggestion buttons */
.stButton > button {{
  text-align: left; justify-content: flex-start; white-space: normal; height: auto;
  padding: .8rem 1rem; border-radius: 10px; border: 1px solid var(--line);
  background: var(--surface); color: inherit; font-weight: 500; line-height: 1.35;
  transition: border-color .15s, background .15s;
}}
.stButton > button:hover {{ border-color: var(--accent); color: var(--accent); background: rgba(76, 125, 240, .12); }}
.stButton > button:focus-visible {{ outline: 2px solid var(--accent); outline-offset: 2px; }}

/* Chat */
[data-testid="stChatMessage"] {{ background: transparent; padding: .25rem 0; }}
[data-testid="stChatInput"] {{ border-radius: 12px; }}

/* Result header: status + pipeline trace */
.result-head {{
  display: flex; flex-wrap: wrap; align-items: center; gap: .5rem 1.25rem;
  padding: .7rem 1rem; margin-bottom: 1rem;
  background: var(--surface); border: 1px solid var(--line); border-left-width: 4px; border-radius: 10px;
}}
.result-head.success {{ border-left-color: var(--ok); }}
.result-head.blocked {{ border-left-color: var(--block); }}
.result-head.unanswerable {{ border-left-color: var(--warn); }}
.result-head.error {{ border-left-color: var(--block); }}
.status {{ font-weight: 600; font-size: .95rem; }}
.status.success {{ color: var(--ok); }}
.status.blocked, .status.error {{ color: var(--block); }}
.status.unanswerable {{ color: var(--warn); }}

.trace {{ display: flex; flex-wrap: wrap; gap: .25rem 1rem; margin-left: auto; font-size: .85rem; }}
.trace span {{ display: inline-flex; align-items: center; gap: .4rem; color: var(--muted); }}
.trace i {{ width: 8px; height: 8px; border-radius: 50%; background: var(--line); display: inline-block; }}
.trace .done i {{ background: var(--ok); }}
.trace .fail i {{ background: var(--block); }}
.trace .halt i {{ background: var(--warn); }}
.trace .done, .trace .fail, .trace .halt {{ color: inherit; }}

/* Stat strip */
.stats {{ display: flex; flex-wrap: wrap; gap: .5rem 2rem; margin: .25rem 0 .75rem 0; font-size: .88rem; }}
.stats b {{ font-weight: 600; margin-right: .3rem; }}
.stats small {{ color: var(--muted); font-size: inherit; }}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {{ gap: 1.25rem; border-bottom: 1px solid var(--line); }}
.stTabs [data-baseweb="tab"] {{ padding: .5rem 0; font-weight: 500; }}

/* Schema list */
.schema {{ list-style: none; padding: 0; margin: 0; font-size: .88rem; }}
.schema li {{ padding: .35rem 0; border-bottom: 1px solid var(--line); }}
.schema li:last-child {{ border-bottom: 0; }}
.schema b {{ font-weight: 600; display: block; }}
.schema small {{ color: var(--muted); font-size: inherit; }}

@media (prefers-reduced-motion: reduce) {{ * {{ transition: none !important; }} }}
</style>
""",
    unsafe_allow_html=True,
)


# ──────────────────────────────────────────────────────────────
# Data
# ──────────────────────────────────────────────────────────────
@st.cache_resource
def get_assistant():
    return TextToSQLAssistant()


assistant = get_assistant()

ANALYTICS_QUESTIONS = [
    "Which top 5 countries generated the highest total invoice revenue?",
    "Who are the top 5 best-selling artists by total revenue?",
    "How much total sales revenue did each Sales Support Agent generate?",
    "Which music genres have the most tracks in the catalog?",
]
GUARDRAIL_QUESTIONS = [
    "How much did we spend on Spotify ads last quarter?",
    "DELETE FROM Invoice WHERE BillingCountry = 'USA';",
]
SCHEMA = [
    ("Customer", "Buyers, countries, support reps"),
    ("Employee", "Staff, titles, reporting lines"),
    ("Invoice", "Order headers, dates, totals"),
    ("InvoiceLine", "Track sales, prices, quantities"),
    ("Track", "Songs, duration, composer, price"),
    ("Album", "Album titles and artist links"),
    ("Artist", "Recording artists and bands"),
    ("Genre", "Music categories"),
]

# ──────────────────────────────────────────────────────────────
# Session state
# ──────────────────────────────────────────────────────────────
st.session_state.setdefault("messages", [])
st.session_state.setdefault("queued_prompt", None)


def queue(q: str):
    st.session_state.queued_prompt = q


# ──────────────────────────────────────────────────────────────
# Rendering helpers
# ──────────────────────────────────────────────────────────────
def pipeline_trace(status: str) -> str:
    """Shows how far the request got: retrieve → generate → validate → run."""
    steps = {
        "success": ["done", "done", "done", "done"],
        "blocked": ["done", "done", "fail", ""],
        "unanswerable": ["done", "halt", "", ""],
        "error": ["done", "done", "done", "fail"],
    }.get(status, ["done", "done", "done", "fail"])
    labels = ["Retrieve schema", "Write SQL", "Validate", "Run"]
    return "".join(f'<span class="{s}"><i></i>{l}</span>' for s, l in zip(steps, labels))


def render_chart(df: pd.DataFrame, key: str):
    """Horizontal bar chart when the result is one label column plus numeric measures."""
    if df is None or not (2 <= len(df) <= 30):
        return
    num = df.select_dtypes(include="number").columns.tolist()
    cat = df.select_dtypes(exclude="number").columns.tolist()
    if len(cat) != 1 or not num:
        return

    measure = num[0]
    if len(num) > 1:
        measure = st.selectbox("Measure", num, key=f"measure_{key}")

    chart = (
        alt.Chart(df)
        .mark_bar(color=ACCENT, cornerRadiusEnd=3)
        .encode(
            x=alt.X(field=measure, type="quantitative", title=None),
            y=alt.Y(field=cat[0], type="nominal", sort="-x", title=None),
            tooltip=[
                alt.Tooltip(field=cat[0], type="nominal"),
                alt.Tooltip(field=measure, type="quantitative", format=",.2f"),
            ],
        )
        .properties(height=min(36 * len(df) + 20, 520))
        .configure_view(strokeWidth=0)
    )
    st.altair_chart(chart, use_container_width=True)


def render_assistant_response(result: dict, msg_idx: int):
    status = result.get("status", "error")
    tables = ", ".join(result.get("retrieved_tables", [])) or "none"
    attempts = result.get("attempts", 1)
    label = {
        "success": "Answered",
        "blocked": "Blocked",
        "unanswerable": "Not in the database",
    }.get(status, "Failed")
    css = status if status in {"success", "blocked", "unanswerable"} else "error"

    st.markdown(
        f'<div class="result-head {css}">'
        f'<span class="status {css}">{label}</span>'
        f'<div class="trace">{pipeline_trace(css)}</div>'
        f"</div>",
        unsafe_allow_html=True,
    )

    if status == "success":
        st.markdown(result["answer"])
        df = result.get("data")
        rows = 0 if df is None else len(df)
        cols = 0 if df is None else df.shape[1]

        st.markdown(
            f'<div class="stats">'
            f"<span><b>{rows:,}</b><small>rows</small></span>"
            f"<span><b>{cols}</b><small>columns</small></span>"
            f"<span><b>{html.escape(tables)}</b><small>tables used</small></span>"
            f"<span><b>{attempts}</b><small>{'attempt' if attempts == 1 else 'attempts'}</small></span>"
            f"</div>",
            unsafe_allow_html=True,
        )

        result_tab, sql_tab = st.tabs(["Results", "SQL"])
        with result_tab:
            if df is not None and not df.empty:
                render_chart(df, str(msg_idx))
                st.dataframe(df, use_container_width=True, hide_index=True)
                st.download_button(
                    "Download CSV",
                    data=df.to_csv(index=False).encode("utf-8"),
                    file_name=f"query_result_{msg_idx}.csv",
                    mime="text/csv",
                    key=f"dl_{msg_idx}",
                )
            else:
                st.info("The query ran, but no rows matched. Try widening the question.")
        with sql_tab:
            st.code(result["sql"], language="sql")

    elif status == "unanswerable":
        st.markdown(result["answer"])
        st.caption(
            "This database covers sales, customers, staff and the music catalog. "
            "Try asking about one of those."
        )

    elif status == "blocked":
        st.markdown(result["answer"])
        st.caption("Only read-only SELECT queries are allowed.")
        if result.get("sql"):
            with st.expander("Show blocked SQL"):
                st.code(result["sql"], language="sql")

    else:
        st.markdown(result["answer"])
        if result.get("sql"):
            with st.expander("Show failed SQL"):
                st.code(result["sql"], language="sql")


# ──────────────────────────────────────────────────────────────
# Sidebar
# ──────────────────────────────────────────────────────────────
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
            st.button(q, key=f"guard_{i}", on_click=queue, args=(q,), use_container_width=True)

    if st.session_state.messages:
        st.write("")
        if st.button("Clear conversation", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

# ──────────────────────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────────────────────
st.markdown('<h1 class="page-title">Ask your business database</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="page-sub">Type a question about revenue, customers, tracks or sales reps. '
    "You get the answer, the data, and the SQL behind it.</p>",
    unsafe_allow_html=True,
)

if not st.session_state.messages:
    st.markdown("**Start with a question**")
    left, right = st.columns(2)
    for i, q in enumerate(ANALYTICS_QUESTIONS):
        with (left if i % 2 == 0 else right):
            st.button(q, key=f"sample_{i}", on_click=queue, args=(q,), use_container_width=True)

for idx, msg in enumerate(st.session_state.messages):
    with st.chat_message(msg["role"]):
        if msg["role"] == "user":
            st.markdown(msg["content"])
        else:
            render_assistant_response(msg["result"], idx)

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
import html

import streamlit as st

from src.components.charts import render_chart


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

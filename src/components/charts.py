import altair as alt
import pandas as pd
import streamlit as st

from src.config import ACCENT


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

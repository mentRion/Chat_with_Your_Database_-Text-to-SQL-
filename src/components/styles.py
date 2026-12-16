import streamlit as st

from src.config import ACCENT, OK, BLOCK, WARN


def inject_styles():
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

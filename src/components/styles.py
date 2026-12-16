import streamlit as st

from src.config import (
    ACCENT,
    ACCENT_HOVER,
    BG_PRIMARY,
    BG_SECONDARY,
    BG_TERTIARY,
    BG_HOVER,
    BORDER,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
    OK,
    BLOCK,
    WARN,
)


def inject_styles():
    st.markdown(
        f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=swap');

:root {{
  --bg-primary: {BG_PRIMARY};
  --bg-secondary: {BG_SECONDARY};
  --bg-tertiary: {BG_TERTIARY};
  --bg-hover: {BG_HOVER};
  --accent: {ACCENT};
  --accent-hover: {ACCENT_HOVER};
  --text-primary: {TEXT_PRIMARY};
  --text-secondary: {TEXT_SECONDARY};
  --text-muted: #707070;
  --line: {BORDER};
  --surface: {BG_SECONDARY};
  --ok: {OK}; --block: {BLOCK}; --warn: {WARN};
  --radius-sm: 4px;
  --radius-md: 6px;
  --radius-lg: 8px;
}}

/* Base surfaces */
html, body, .stApp {{ background: var(--bg-primary); color: var(--text-primary); }}
[data-testid="stAppViewContainer"] {{ background: var(--bg-primary); }}
[data-testid="stHeader"] {{ background: var(--bg-primary); }}
[data-testid="stBottom"], [data-testid="stBottom"] > div {{ background: var(--bg-primary); }}

/* Type */
html, body, .stApp, .stMarkdown, p, label, button, input, textarea, li, h1, h2, h3 {{
  font-family: 'Inter', system-ui, sans-serif;
}}
h1, h2, h3 {{ letter-spacing: -0.02em; color: var(--text-primary); }}
code, pre, .stCode, [data-testid="stCode"] *,
[data-testid="stDataFrame"], [data-testid="stTable"] {{
  font-family: 'IBM Plex Mono', ui-monospace, monospace !important;
}}

/* Layout */
.block-container {{ max-width: 1040px; padding-top: 2rem; padding-bottom: 6rem; }}
footer, #MainMenu {{ visibility: hidden; }}

/* Sidebar: dark charcoal with subtle separators */
[data-testid="stSidebar"] {{ background: var(--bg-secondary); border-right: 1px solid var(--line); }}
[data-testid="stSidebar"] .block-container {{ padding-top: 1.25rem; }}
[data-testid="stSidebar"] hr {{ border-color: var(--line); }}

/* Page header */
.page-title {{ font-size: 2rem; font-weight: 700; line-height: 1.15; margin: 0 0 .35rem 0; color: var(--text-primary); }}
.page-sub {{ color: var(--text-secondary); font-size: .98rem; max-width: 62ch; margin: 0 0 1.5rem 0; }}

/* Brand in sidebar */
.brand {{ font-weight: 700; font-size: 1.1rem; margin-bottom: .15rem; color: var(--text-primary); }}
.brand {{ display: inline-block; border-left: 3px solid var(--accent); padding-left: .55rem; }}
.brand-sub {{ color: var(--text-secondary); font-size: .85rem; margin-bottom: 1.25rem; }}

/* Buttons: dark surfaces, neon green primary actions, subtle hover */
.stButton > button, .stDownloadButton > button {{
  text-align: left; justify-content: flex-start; white-space: normal; height: auto;
  padding: .7rem .9rem; border-radius: var(--radius-md);
  border: 1px solid var(--line); background: var(--bg-tertiary); color: var(--text-primary);
  font-weight: 500; line-height: 1.35; box-shadow: none;
  transition: border-color .15s, background .15s, color .15s;
}}
.stButton > button:hover, .stDownloadButton > button:hover {{
  border-color: var(--accent-hover); background: var(--bg-hover); color: var(--accent);
}}
.stButton > button:focus-visible, .stDownloadButton > button:focus-visible {{
  outline: 2px solid var(--accent); outline-offset: 2px;
}}
.stButton > button[kind="primary"] {{
  background: var(--accent); border-color: var(--accent); color: var(--bg-primary);
  font-weight: 600; text-align: center; justify-content: center;
}}
.stButton > button[kind="primary"]:hover {{
  background: var(--accent-hover); border-color: var(--accent-hover); color: var(--bg-primary);
}}

/* Inputs and selects */
[data-baseweb="input"], [data-baseweb="select"] > div, [data-baseweb="textarea"] {{
  background: var(--bg-secondary) !important; border-color: var(--line) !important;
  color: var(--text-primary) !important; border-radius: var(--radius-md) !important;
}}
[data-baseweb="select"] > div:hover {{ border-color: var(--accent-hover) !important; }}

/* Chat */
[data-testid="stChatMessage"] {{ background: transparent; padding: .25rem 0; }}
[data-testid="stChatMessageAvatarUser"], [data-testid="stChatMessageAvatarAssistant"] {{
  background: var(--bg-tertiary); border: 1px solid var(--line);
}}
[data-testid="stChatInput"] {{
  background: var(--bg-secondary); border-radius: var(--radius-lg);
  border: 1px solid var(--line);
}}
[data-testid="stChatInput"]:focus-within {{ border-color: var(--accent); }}
[data-testid="stChatInput"] textarea {{ color: var(--text-primary) !important; }}
[data-testid="stChatInput"] button {{ color: var(--accent); }}
[data-testid="stChatInput"] button:hover {{ background: var(--bg-hover); }}

/* Result header: status + pipeline trace */
.result-head {{
  display: flex; flex-wrap: wrap; align-items: center; gap: .5rem 1.25rem;
  padding: .65rem .9rem; margin-bottom: .9rem;
  background: var(--bg-secondary); border: 1px solid var(--line); border-left-width: 3px;
  border-radius: var(--radius-md);
}}
.result-head.success {{ border-left-color: var(--ok); }}
.result-head.blocked {{ border-left-color: var(--block); }}
.result-head.unanswerable {{ border-left-color: var(--warn); }}
.result-head.error {{ border-left-color: var(--block); }}
.status {{ font-weight: 600; font-size: .92rem; }}
.status.success {{ color: var(--ok); }}
.status.blocked, .status.error {{ color: var(--block); }}
.status.unanswerable {{ color: var(--warn); }}

.trace {{ display: flex; flex-wrap: wrap; gap: .25rem 1rem; margin-left: auto; font-size: .82rem; }}
.trace span {{ display: inline-flex; align-items: center; gap: .4rem; color: var(--text-secondary); }}
.trace i {{ width: 7px; height: 7px; border-radius: 50%; background: var(--line); display: inline-block; }}
.trace .done i {{ background: var(--ok); }}
.trace .fail i {{ background: var(--block); }}
.trace .halt i {{ background: var(--warn); }}
.trace .done, .trace .fail, .trace .halt {{ color: inherit; }}

/* Stat strip */
.stats {{
  display: flex; flex-wrap: wrap; gap: .4rem 1.75rem; margin: .25rem 0 .75rem 0;
  padding: .55rem .9rem; font-size: .84rem;
  background: var(--bg-secondary); border: 1px solid var(--line); border-radius: var(--radius-md);
}}
.stats b {{ font-weight: 500; margin-right: .3rem; font-family: 'IBM Plex Mono', monospace; color: var(--text-primary); }}
.stats span:first-child b {{ color: var(--accent); }}
.stats small {{ color: var(--text-secondary); font-size: inherit; }}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {{ gap: 1.25rem; border-bottom: 1px solid var(--line); }}
.stTabs [data-baseweb="tab"] {{ padding: .5rem 0; font-weight: 500; color: var(--text-secondary); }}
.stTabs [data-baseweb="tab"][aria-selected="true"] {{ color: var(--accent); }}
.stTabs [data-baseweb="tab-highlight"] {{ background: var(--accent); }}

/* Code blocks and expanders */
[data-testid="stCode"] pre, .stCode pre {{
  background: var(--bg-secondary) !important; border: 1px solid var(--line); border-radius: var(--radius-md);
}}
[data-testid="stExpander"] {{
  background: var(--bg-secondary); border: 1px solid var(--line); border-radius: var(--radius-md);
}}
[data-testid="stExpander"] summary:hover {{ color: var(--accent); }}

/* Dense dataframe */
[data-testid="stDataFrame"] {{
  border: 1px solid var(--line); border-radius: var(--radius-md); font-size: .82rem;
}}

/* Schema list */
.schema {{ list-style: none; padding: 0; margin: 0; font-size: .85rem; }}
.schema li {{ padding: .4rem .1rem; border-bottom: 1px solid var(--line); }}
.schema li:last-child {{ border-bottom: 0; }}
.schema b {{ font-weight: 500; display: block; font-family: 'IBM Plex Mono', monospace; color: var(--text-primary); }}
.schema small {{ color: var(--text-secondary); font-size: inherit; }}

@media (prefers-reduced-motion: reduce) {{ * {{ transition: none !important; }} }}
</style>
""",
        unsafe_allow_html=True,
    )

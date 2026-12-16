# DataPulse

Ask questions about the retail database in plain English. Queries are read-only.

## Project structure

```
.
├── app.py                      # Streamlit entrypoint (layout only)
├── .streamlit/
│   └── config.toml             # Streamlit theme and client config
├── src/
│   ├── config.py               # Colors, sample questions, table list
│   ├── state.py                # Session state helpers
│   ├── sql_engine.py           # Text-to-SQL logic, SQL safety checks, DB execution
│   ├── rag_store.py            # ChromaDB schema and example retrieval
│   ├── schema_metadata.py      # Table descriptions and few-shot SQL examples
│   └── components/
│       ├── styles.py           # Page CSS
│       ├── sidebar.py          # Brand, schema list, guardrail buttons
│       ├── chat.py             # Header, sample questions, message list
│       ├── result.py           # Assistant result card (status, stats, SQL, table)
│       └── charts.py           # Result bar chart
├── scripts/
│   ├── setup_db.py             # Build the sample retail database
│   ├── setup_real_db.py        # Download the Chinook database
│   └── evaluate.py             # Benchmark the assistant
├── data/
│   └── retail.db               # SQLite database
├── chroma_db/                  # Local ChromaDB store
├── requirements.txt
└── .env                        # Cloudflare credentials (not committed)
```

## Setup

1. Install the packages: `pip install -r requirements.txt`
2. Add `CF_ACCOUNT_ID` and `CF_API_TOKEN` to `.env`.
3. (Optional) Build the database: `python scripts/setup_real_db.py`

## Run

```
streamlit run app.py
```

## Evaluate

```
python scripts/evaluate.py
```

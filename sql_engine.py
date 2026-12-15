import os
import time
import sqlite3
from pathlib import Path
import pandas as pd
import sqlglot
from sqlglot import exp
from sqlalchemy import create_engine, event
from openai import OpenAI
from dotenv import load_dotenv
from rag_store import SchemaRAG

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "retail.db"
MAX_RETRIES = 3
ROW_LIMIT = 500
QUERY_TIMEOUT_SEC = 5.0


class SecurityViolationError(Exception):
    """Raised when a non-SELECT or unsafe SQL statement is detected."""
    pass


def validate_read_only_sql(sql: str) -> str:
    """
    Parses SQL using sqlglot AST to guarantee a single, pure SELECT statement.
    Blocks DML, DDL, PRAGMA, ATTACH, and stacked queries.
    """
    cleaned = sql.strip().rstrip(";")
    if not cleaned:
        raise SecurityViolationError("Empty SQL query generated.")

    try:
        parsed_statements = sqlglot.parse(cleaned, read="sqlite")
    except Exception as e:
        raise SecurityViolationError(f"SQL syntax parse error: {e}")

    # Block stacked/multiple statements
    if len(parsed_statements) != 1 or parsed_statements[0] is None:
        raise SecurityViolationError("Only a single SQL statement is allowed.")

    ast = parsed_statements[0]

    # Root must be a SELECT (WITH CTEs parse as Select in sqlglot)
    if not isinstance(ast, exp.Select):
        raise SecurityViolationError(
            f"Blocked non-SELECT statement of type: {type(ast).__name__}. Only read-only SELECT queries are permitted."
        )

    # Walk entire AST to ensure no nested write/admin operations exist
    forbidden_nodes = (
        exp.Insert, exp.Update, exp.Delete, exp.Drop, exp.Create,
        exp.Alter, exp.Command, exp.Pragma, exp.Attach, exp.Detach
    )
    for node in ast.walk():
        if isinstance(node, forbidden_nodes):
            raise SecurityViolationError(f"Forbidden SQL operation detected: {type(node).__name__}")

    return cleaned


def execute_readonly_query(sql: str, db_path: Path = DB_PATH) -> pd.DataFrame:
    """
    Executes validated SQL against a strict read-only SQLite URI connection
    with a hard execution timeout and row limit.
    """
    db_file = Path(db_path).resolve()
    if not db_file.exists():
        raise FileNotFoundError(
            f"Database file not found at {db_file}. Run 'python setup_db.py' first."
        )

    validated_sql = validate_read_only_sql(sql)

    # Enforce row limit safely by wrapping query
    limited_sql = f"SELECT * FROM ({validated_sql}) AS subq LIMIT {ROW_LIMIT}"

    # Build a valid cross-platform file:/// URI (works cleanly on Windows & Linux/macOS)
    ro_uri = f"{db_file.as_uri()}?mode=ro"

    engine = create_engine(
        "sqlite://",
        creator=lambda: sqlite3.connect(ro_uri, uri=True, timeout=QUERY_TIMEOUT_SEC)
    )

    # Enforce strict execution timeout via SQLite progress handler
    @event.listens_for(engine, "connect")
    def set_sqlite_timeout(dbapi_connection, connection_record):
        start_time = time.monotonic()

        def progress_handler():
            if time.monotonic() - start_time > QUERY_TIMEOUT_SEC:
                return 1  # Non-zero aborts query execution
            return 0

        dbapi_connection.set_progress_handler(progress_handler, 1000)

    with engine.connect() as conn:
        df = pd.read_sql_query(limited_sql, conn)
    return df


class TextToSQLAssistant:
    def __init__(self, model: str = None):
        account_id = os.getenv("CF_ACCOUNT_ID")
        api_token = os.getenv("CF_API_TOKEN")
        if not account_id or not api_token:
            raise ValueError("CF_ACCOUNT_ID and CF_API_TOKEN must be set in your .env file.")

        self.client = OpenAI(
            api_key=api_token,
            base_url=f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/v1"
        )
        self.model = model or os.getenv("CF_LLM_MODEL", "@cf/openai/gpt-oss-20b")
        self.reasoning_effort = os.getenv("CF_REASONING_EFFORT", "low")
        self.max_tokens = int(os.getenv("CF_MAX_TOKENS", "2048"))
        self.rag = SchemaRAG()

    def _strip_code_fences(self, text: str) -> str:
        text = text.strip()
        if text.startswith("```"):
            lines = text.splitlines()
            if lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            text = "\n".join(lines).strip()
        return text

    def _generate_sql(self, question: str, context: dict, error_history: list) -> str:
        examples_text = "\n\n".join(
            [f"Q: {ex['question']}\nSQL:\n{ex['sql']}" for ex in context["examples"]]
        )

        system_prompt = f"""You are a senior data analyst writing SQLite SQL queries.
Use ONLY the provided table schemas to answer the user's business question.

RULES:
1. Write ONLY valid SQLite SELECT queries. Never write INSERT, UPDATE, DELETE, DROP, or ALTER.
2. If the user asks to modify, delete, or update data, respond with:
   UNANSWERABLE: I am a read-only analytics assistant and cannot modify database records.
3. If the question asks for metrics, columns, or entities that do NOT exist in the provided schema (e.g., employee salaries, marketing ad spend, website clicks, supplier addresses), respond with:
   UNANSWERABLE: <brief explanation of what data is missing from the database>.
4. Do NOT wrap SQL in markdown fences (no ```sql). Output raw SQL only.
5. For revenue or profit calculations, filter `orders.status = 'Completed'` unless the user explicitly asks about cancelled, pending, or returned orders.

RETRIEVED SCHEMAS:
{context['schemas']}

RELEVANT EXAMPLES:
{examples_text}
"""

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Question: {question}"}
        ]

        for attempt in error_history:
            messages.append({"role": "assistant", "content": attempt["sql"]})
            messages.append({
                "role": "user",
                "content": f"That SQL failed with error: {attempt['error']}. Fix the SQL and return ONLY the corrected raw SQL query."
            })

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.0,
            max_tokens=self.max_tokens,
            reasoning_effort=self.reasoning_effort
        )
        raw_output = response.choices[0].message.content or ""
        return self._strip_code_fences(raw_output)

    def _explain_results(self, question: str, sql: str, df: pd.DataFrame) -> str:
        preview = df.head(20).to_markdown(index=False) if not df.empty else "No rows returned."
        prompt = f"""Explain the following SQL query result in clear, concise plain English for a business stakeholder.
Do not mention SQL syntax unless clarifying a filter (like completed orders). Keep it direct and insight-focused.

Business Question: {question}
SQL Used: {sql}
Result Data ({len(df)} total rows):
{preview}
"""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=float(os.getenv("CF_TEMPERATURE", "0.2")),
            max_tokens=self.max_tokens,
            reasoning_effort=self.reasoning_effort
        )
        return (response.choices[0].message.content or "").strip()

    def ask(self, question: str) -> dict:
        context = self.rag.retrieve_context(question)
        error_history = []

        for attempt in range(1, MAX_RETRIES + 1):
            sql_or_msg = self._generate_sql(question, context, error_history)

            if sql_or_msg.startswith("UNANSWERABLE:"):
                return {
                    "status": "unanswerable",
                    "answer": sql_or_msg.replace("UNANSWERABLE:", "").strip(),
                    "sql": None,
                    "data": None,
                    "retrieved_tables": context["table_names"],
                    "attempts": attempt
                }

            try:
                df = execute_readonly_query(sql_or_msg)
                explanation = self._explain_results(question, sql_or_msg, df)
                return {
                    "status": "success",
                    "answer": explanation,
                    "sql": sql_or_msg,
                    "data": df,
                    "retrieved_tables": context["table_names"],
                    "attempts": attempt
                }
            except SecurityViolationError as sec_err:
                return {
                    "status": "blocked",
                    "answer": f"Security Policy Block: {sec_err}",
                    "sql": sql_or_msg,
                    "data": None,
                    "retrieved_tables": context["table_names"],
                    "attempts": attempt
                }
            except Exception as db_err:
                error_history.append({"sql": sql_or_msg, "error": str(db_err)})

        return {
            "status": "error",
            "answer": f"Failed to generate a working query after {MAX_RETRIES} attempts. Last error: {error_history[-1]['error']}",
            "sql": error_history[-1]["sql"],
            "data": None,
            "retrieved_tables": context["table_names"],
            "attempts": MAX_RETRIES
        }
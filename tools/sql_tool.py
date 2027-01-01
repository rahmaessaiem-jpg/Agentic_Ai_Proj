import re
import sqlite3

from langchain_core.tools import tool
from langchain_groq import ChatGroq

from config import GROQ_API_KEY, LLM_MODEL
from database.database import get_database_connection


llm = ChatGroq(
    model=LLM_MODEL,
    api_key=GROQ_API_KEY,
    temperature=0
)


def get_database_schema():
    connection = get_database_connection(read_only=True)

    try:
        tables = connection.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name NOT LIKE 'sqlite_%'
        """).fetchall()

        schema_description = []

        for (table_name,) in tables:
            columns = connection.execute(
                f"PRAGMA table_info({table_name})"
            ).fetchall()

            column_names = [column[1] for column in columns]

            schema_description.append(
                f"Table: {table_name}\n"
                f"Columns: {', '.join(column_names)}"
            )

        return "\n\n".join(schema_description)

    finally:
        connection.close()


def generate_sql(question: str) -> str:
    schema = get_database_schema()

    prompt = f"""
You are an expert SQLite query generator.

Database schema:
{schema}

User question:
{question}

Generate one valid SQLite SELECT query that answers the question.

Rules:
- Use only the tables and columns in the schema.
- Use JOIN when information from multiple tables is required.
- Support filtering, grouping and aggregation when appropriate.
- Never generate INSERT, UPDATE, DELETE, DROP, ALTER or CREATE.
- Return only SQL, without Markdown or explanations.
"""

    response = llm.invoke(prompt)

    sql = response.content.strip()
    sql = re.sub(r"^```sql\s*", "", sql, flags=re.IGNORECASE)
    sql = re.sub(r"^```\s*", "", sql)
    sql = re.sub(r"\s*```$", "", sql)

    return sql.strip()


def validate_sql(sql: str) -> bool:
    normalized = sql.strip().upper()

    if not normalized.startswith(("SELECT", "WITH")):
        return False

    # Only one SQL statement is allowed.
    if ";" in normalized.rstrip(";"):
        return False

    forbidden = [
        "INSERT", "UPDATE", "DELETE", "DROP",
        "ALTER", "CREATE", "REPLACE", "ATTACH",
        "DETACH", "PRAGMA", "VACUUM"
    ]

    if re.search(
        r"\b(" + "|".join(forbidden) + r")\b",
        normalized
    ):
        return False

    return True


@tool
def query_database(question: str) -> str:
    """
    Query the project's relational SQLite database.

    Use this tool for questions about viewing sessions,
    video categories, platforms, participants, viewing duration,
    completion rates and self-reported attention scores.
    """

    try:
        sql = generate_sql(question)

        if not validate_sql(sql):
            return "The generated SQL query was rejected because it is not a permitted read-only query."

        connection = get_database_connection(read_only=True)

        try:
            connection.execute("PRAGMA query_only = ON")

            cursor = connection.execute(sql)
            rows = cursor.fetchmany(100)

            if not rows:
                return "The database query returned no results."

            columns = [description[0] for description in cursor.description]

            output = [
                "Generated SQL:",
                sql,
                "",
                "Database results:",
                str(columns)
            ]

            output.extend(str(row) for row in rows)

            return "\n".join(output)

        finally:
            connection.close()

    except sqlite3.Error as error:
        return f"Database query error: {error}"

    except Exception as error:
        return f"SQL tool error: {error}"
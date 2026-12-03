
import os
import sqlite3
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq
from database import DB_PATH

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


def get_database_schema():

    db_uri = Path(DB_PATH).resolve().as_uri() + "?mode=ro"

    conn = sqlite3.connect(db_uri, uri=True)

    try:
        tables = conn.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name NOT LIKE 'sqlite_%'
        """).fetchall()

        schema = []

        for (table_name,) in tables:

            columns = conn.execute(
                f'PRAGMA table_info("{table_name}")'
            ).fetchall()

            column_details = [
                f"{column[1]} ({column[2]})"
                for column in columns
            ]

            schema.append(
                f"Table: {table_name}\n"
                f"Columns: {', '.join(column_details)}"
            )

        return "\n\n".join(schema)

    finally:
        conn.close()


def reflect_and_correct(question, failed_sql, error):

    schema = get_database_schema()

    prompt = f"""
You are an expert SQLite SQL debugging and reflection agent.

Your job is to analyze a failed SQL query and generate
a corrected query.

USER QUESTION:
{question}

DATABASE SCHEMA:
{schema}

FAILED SQL QUERY:
{failed_sql}

SQL EXECUTION ERROR:
{error}

YOUR TASK:

1. Understand the original user question.
2. Analyze the failed SQL query.
3. Identify the reason for the failure.
4. Compare table names and column names against the schema.
5. Correct the SQL query while preserving the original intent.
6. Do not invent tables or columns.
7. Generate SQLite-compatible SQL.
8. Generate SELECT or WITH queries only.

Return ONLY the corrected SQL query.
Do not include explanations, markdown or code fences.
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0
    )

    corrected_sql = response.choices[0].message.content.strip()

   
    if corrected_sql.startswith("```"):
        corrected_sql = corrected_sql.split("\n", 1)[1]
        corrected_sql = corrected_sql.rsplit("```", 1)[0]

    return corrected_sql.strip()

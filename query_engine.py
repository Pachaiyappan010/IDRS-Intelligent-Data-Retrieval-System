"""
query_engine.py  —  IDRS
Executes SQL against the SQLite database and returns structured results.
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "data.db")


def run_query(sql: str):
    """
    Execute a SQL statement and return:
      - str             → error or no-data message
      - int / float     → single aggregation value
      - dict            → {"columns": [...], "rows": [...]}
    """
    if sql == "UNKNOWN":
        return "Sorry, I cannot understand this question."

    conn = None
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row          # named columns
        cursor = conn.cursor()

        cursor.execute(sql)

        if cursor.description is None:          # non-SELECT statement
            conn.commit()
            return "Query executed successfully."

        column_names = [desc[0] for desc in cursor.description]
        rows = cursor.fetchall()

        if not rows:
            return "No records found."

        # Single aggregation (COUNT, SUM, AVG, MAX, MIN with unnamed column)
        if len(rows) == 1 and len(rows[0]) == 1:
            return rows[0][0]

        # Full result set
        return {
            "columns": column_names,
            "rows": [tuple(row) for row in rows],
        }

    except sqlite3.OperationalError as e:
        return f"SQL Error: {e}"
    except Exception as e:
        return f"Unexpected Error: {e}"
    finally:
        if conn:
            conn.close()

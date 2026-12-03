
import sqlite3
import pandas as pd
from database import DB_PATH


def execute_sql(query):

    try:
        conn = sqlite3.connect(DB_PATH)

        df = pd.read_sql_query(query, conn)

        conn.close()

        return {
            "success": True,
            "data": df,
            "error": None
        }

    except Exception as e:

        return {
            "success": False,
            "data": None,
            "error": str(e)
        }

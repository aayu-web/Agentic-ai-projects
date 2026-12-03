
from sql_executor import execute_sql
from database import DB_PATH
import sqlite3



print("DATABASE PATH:", DB_PATH)

conn = sqlite3.connect(DB_PATH)

tables = conn.execute(
    "SELECT name FROM sqlite_master WHERE type='table'"
).fetchall()

print("\nAVAILABLE TABLES:")
print(tables)

conn.close()



query = """
SELECT
    product_id,
    product_name,
    SUM(qty_delta) AS current_stock
FROM transactions
GROUP BY product_id, product_name
ORDER BY current_stock DESC
LIMIT 1;
"""



print("\nEXECUTING SQL QUERY...")

result = execute_sql(query)



if result["success"]:

    print("\nQUERY EXECUTED SUCCESSFULLY")
    print("\nRESULT:")
    print(result["data"].to_string(index=False))

else:

    print("\nQUERY FAILED")
    print("ERROR:", result["error"])

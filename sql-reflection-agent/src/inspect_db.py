import sqlite3
import pandas as pd 
from database import DB_PATH 
conn = sqlite3.connect(DB_PATH)


schema = pd.read_sql_query(
    "PRAGMA table_info(transactions)",
    conn

)

print("\nDATABASE SCHEMA")
print(schema)

df = pd.read_sql_query(
    "SELECT * FROM transactions LIMIT 10",
    conn
)

print("\nSAMPLE TRANSACTIONS")
print(df.to_string(index=False))

# Count total records
count = pd.read_sql_query(
    "SELECT COUNT(*) AS total_records FROM transactions",
    conn
)

print("\nTOTAL RECORDS")
print(count)

conn.close()

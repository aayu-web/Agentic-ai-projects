import os 
from dotenv import load_dotenv
from groq import Groq 

load_dotenv()
client = Groq(
    api_key = os.getenv("GROQ_API_KEY")
)

def generate_sql(question , schema):
    prompt =f"""
You are an expert in SQlite SQL developer 
your task is to convert natural language questions 
into accurate SQLite queries 
DATABASE SCHEMA:
{schema}
IMPORTANT DATABASE RULES:
1.The table name is transaction 
2.each row represents an inventory event 
3.qty_delta represents the change in stock 
4.positive qty_delta means stcok added 
5.negative qty_delta means stock removed 
6.Current stock = SUM(qty_delta)
7.price_update events have NULL unit_price 
9.Use only columns present in shcema 
10 . Generate SELECT quesries only 
11. Never egenerate INSERT , UPDATE , DELETE or DROP 
USER QUESTION : 
{question}
Return ONLY the SQL query.
Do not include markdown or explanations"""

    response = client.chat.completions.create(
        model = "openai/gpt-oss-120b",
        messages = [
            {"role":"user","content":prompt}
        ],
        temperature = 0 

    )

    sql = response.choices[0].message.content.strip()
    return sql

if __name__ == "__main__":

    schema = """
    transactions(
        id INTEGER,
        product_id INTEGER,
        product_name TEXT,
        brand TEXT,
        category TEXT,
        color TEXT,
        action TEXT,
        qty_delta INTEGER,
        unit_price REAL,
        notes TEXT,
        ts DATETIME
    )
    """

    question = "Which product has the highest current stock?"

    sql = generate_sql(question, schema)

    print("GENERATED SQL:")
    print(sql)
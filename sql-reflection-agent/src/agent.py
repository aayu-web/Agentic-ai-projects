
from sql_generator import generate_sql
from sql_executor import execute_sql
from reflection import reflect_and_correct, get_database_schema


def clean_sql(query):
    """Remove markdown code fences if the LLM adds them."""
    query = query.strip()

    if query.startswith("```"):
        query = query.split("\n", 1)[1]
        query = query.rsplit("```", 1)[0]

    return query.strip()


def run_agent(question, max_retries=2):

    history = []

    try:
       
        schema = get_database_schema()

       
        sql = generate_sql(question, schema)
        sql = clean_sql(sql)

       
        for attempt in range(max_retries + 1):

            print(f"\nAttempt {attempt + 1}")
            print("SQL:", sql)

            result = execute_sql(sql)

            history.append({
                "attempt": attempt + 1,
                "sql": sql,
                "success": result["success"],
                "error": result["error"]
            })

          
            if result["success"]:
                return {
                    "success": True,
                    "question": question,
                    "sql": sql,
                    "data": result["data"],
                    "history": history,
                    "error": None
                }

           
            if attempt == max_retries:
                break

            print("Query failed. Starting reflection...")

          
            sql = reflect_and_correct(
                question,
                sql,
                result["error"]
            )

            sql = clean_sql(sql)

        return {
            "success": False,
            "question": question,
            "sql": sql,
            "data": None,
            "history": history,
            "error": history[-1]["error"]
        }

    except Exception as e:
        return {
            "success": False,
            "question": question,
            "sql": None,
            "data": None,
            "history": history,
            "error": str(e)
        }

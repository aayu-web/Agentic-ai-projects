
from sql_executor import execute_sql
from reflection import reflect_and_correct


question = "Which product has the highest current stock?"


failed_sql = """
SELECT product_name, SUM(qty_delta) AS current_stock
FROM transaction
GROUP BY product_name
ORDER BY current_stock DESC
LIMIT 1;
"""

print("ORIGINAL SQL:")
print(failed_sql)



result = execute_sql(failed_sql)

if not result["success"]:

    print("\nQUERY FAILED")
    print("ERROR:", result["error"])


    corrected_sql = reflect_and_correct(
        question=question,
        failed_sql=failed_sql,
        error=result["error"]
    )

    print("\nREFLECTION AGENT GENERATED:")
    print(corrected_sql)

    retry_result = execute_sql(corrected_sql)

    if retry_result["success"]:

        print("\nCORRECTED QUERY EXECUTED SUCCESSFULLY")
        print(retry_result["data"].to_string(index=False))

    else:

        print("\nCORRECTION FAILED")
        print("ERROR:", retry_result["error"])

else:

    print("\nORIGINAL QUERY EXECUTED SUCCESSFULLY")
    print(result["data"])

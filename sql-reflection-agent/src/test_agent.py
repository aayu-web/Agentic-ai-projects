
from agent import run_agent

question = "Which product has the highest current stock?"

result = run_agent(question)

print("\n" + "=" * 50)
print("FINAL AGENT RESULT")
print("=" * 50)

if result["success"]:
    print("\nQuestion:", result["question"])
    print("\nFinal SQL:")
    print(result["sql"])

    print("\nQuery Result:")
    print(result["data"].to_string(index=False))

    print("\nAgent completed successfully!")

else:
    print("\nAgent failed.")
    print("Error:", result["error"])

print("\nExecution History:")

for item in result["history"]:
    print(f"\nAttempt: {item['attempt']}")
    print("Success:", item["success"])
    print("SQL:", item["sql"])

    if item["error"]:
        print("Error:", item["error"])

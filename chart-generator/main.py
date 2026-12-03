
import os
import re
import base64
import pandas as pd
import matplotlib.pyplot as plt
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

df = pd.read_csv("data/index_1.csv")

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


def clean_generated_code(code):
    code = code.strip()
    code = re.sub(r"^```(?:python)?\s*", "", code)
    code = re.sub(r"\s*```$", "", code)
    return code.strip()


def generate_chart_code(user_request, df):

    columns = df.columns.tolist()

    prompt = f"""
You are an expert Python data visualization developer.

Generate executable Python code using pandas and matplotlib.

Dataset columns: {columns}
User request: {user_request}

DATA RULES:
1. The column 'money' contains numeric transaction revenue.
2. The column 'coffee_name' contains coffee product names.
3. The column 'cash_type' contains payment method categories.
4. The column 'card' contains card identifiers and missing values.
5. Never include text columns in mathematical calculations.
6. Never modify the original DataFrame.
7. Use only relevant columns for calculations.
8. Handle missing values appropriately.

CHART RULES:
1. Use the existing DataFrame named df.
2. Use matplotlib.
3. Add a meaningful title and axis labels.
4. Save the chart as outputs/chart_v1.png.
5. Create the outputs directory if necessary.
6. Do not use plt.show().
7. Close the figure after saving.
8. Return only executable Python code without markdown formatting.
9. Never pass unsupported arguments to matplotlib functions.
10. Never use ha or va inside ax.tick_params().
11. For tick label alignment, use plt.setp().
12. Ensure generated code is syntactically valid.
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=0.2
    )

    code = response.choices[0].message.content

    return clean_generated_code(code)


def execute_chart_code(code, df, chart_path):

    try:
        os.makedirs("outputs", exist_ok=True)

        if os.path.exists(chart_path):
            os.remove(chart_path)

        code = code.replace(
            "outputs/chart_v1.png",
            chart_path
        )

        exec(
            code,
            {
                "__builtins__": __builtins__,
                "df": df,
                "pd": pd,
                "plt": plt,
                "os": os
            }
        )

        if not os.path.exists(chart_path):
            raise FileNotFoundError("Chart was not generated.")

        print(f"Chart generated successfully: {chart_path}")

        return True

    except Exception as e:
        print("Error while generating chart:", e)
        return False
    if not os.path.isfile(chart_path):
        raise FileNotFoundError("chart was not generated")

    if os.path.getsize(chart_path)==0:
        raise ValueError("Generated chart is empty")


def encode_image(image_path):

    with open(image_path, "rb") as image_file:
        return base64.b64encode(
            image_file.read()
        ).decode("utf-8")


def reflect_on_chart(chart_path, original_code, user_request):

    base64_image = encode_image(chart_path)

    prompt = f"""
You are an expert data visualization reviewer.

Original user request:
{user_request}

Original Python plotting code:
{original_code}

Examine the provided chart image.

Evaluate:
1. Is the chart appropriate for the request?
2. Are the title and axis labels clear?
3. Are the values and categories readable?
4. Is the layout visually appealing?
5. What specific improvements can be made?
9. Never pass unsupported arguments to matplotlib functions.
10. Never use ha or va inside ax.tick_params().
11. For tick label alignment, use plt.setp().
12. Ensure generated code is syntactically valid.

Do not invent problems.
Focus on meaningful improvements.
Do not rewrite the code.
Give actionable feedback for generating an improved chart.

Return your feedback in clear bullet points.
"""

    response = client.chat.completions.create(
        model="qwen/qwen3.8-27b",
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": prompt
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/png;base64,{base64_image}"
                        }
                    }
                ]
            }
        ],
        temperature=0.2,
        max_completion_tokens=1024
    )

    return response.choices[0].message.content


def improve_chart_code(original_code, feedback, user_request, df):

    prompt = f"""
You are an expert Python data visualization developer.

Original user request:
{user_request}

Original plotting code:
{original_code}

Visual reflection feedback:
{feedback}

Dataset columns:
{df.columns.tolist()}

Your task:
1. Improve the original plotting code using the reflection feedback.
2. Preserve the original user's analytical requirements.
3. Use the existing DataFrame named df.
4. Do not modify the original DataFrame.
5. Use only relevant columns.
6. Handle missing values appropriately.
7. Save the improved chart as outputs/chart_v1.png.
8. Create the outputs directory if necessary.
9. Use matplotlib.
10. Do not use plt.show().
11. Close the figure after saving.
12. Return only executable Python code without markdown.

"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=0.2
    )

    code = response.choices[0].message.content

    return clean_generated_code(code)


def main():

    user_request = "Create a bar chart showing the total revenue for each coffee type."

    print("\nGenerating Initial Chart Code...\n")

    generated_code = generate_chart_code(
        user_request,
        df
    )

    print("Initial Generated Code:\n")
    print(generated_code)

    success = execute_chart_code(
        generated_code,
        df,
        "outputs/chart_v1.png"
    )

    if not success:
        return

    print("\nAnalyzing Initial Chart...\n")

    feedback = reflect_on_chart(
        "outputs/chart_v1.png",
        generated_code,
        user_request
    )

    print("Reflection Feedback:\n")
    print(feedback)

    print("\nGenerating Improved Chart Code...\n")

    improved_code = improve_chart_code(
        generated_code,
        feedback,
        user_request,
        df
    )

    print("Improved Generated Code:\n")
    print(improved_code)

    improved_success = execute_chart_code(
        improved_code,
        df,
        "outputs/chart_v2.png"
    )

    if improved_success:
        print("\nSelf-correction completed successfully!")
        print("\nOriginal Chart: outputs/chart_v1.png")
        print("Improved Chart: outputs/chart_v2.png")

    else:
        print("\nImproved chart generation failed.")


if __name__ == "__main__":
    main()

# Agentic AI Chart Generation

An AI-powered chart generation system that converts natural language requests into visualizations using LLMs, Python, and computer vision.

## Features

- Natural language to Python chart generation.
- LLM-powered code generation using Groq.
- Automated Python code execution.
- Chart visualization using Matplotlib.
- Visual chart evaluation using Qwen Vision.
- AI-generated feedback and chart improvements.
- Self-correction workflow.
- Generates both original and improved charts.

## Architecture

1. User provides a chart generation request.
2. Groq LLM generates Python visualization code.
3. Generated code is executed using Python.
4. Matplotlib generates the initial chart.
5. Qwen Vision analyzes the generated chart.
6. The vision model provides improvement feedback.
7. Groq generates improved plotting code.
8. Python executes the improved code.
9. The system generates the final improved chart.

## Tech Stack

- Python
- Groq API
- GPT-OSS-120B
- Qwen Vision
- Pandas
- Matplotlib
- Python-dotenv

## Project Structure

```text
agentic-ai-projects/
│
├── data/
│   └── index_1.csv
│
├── outputs/
│   ├── chart_v1.png
│   └── chart_v2.png
│
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation

Clone the repository:

```bash
git clone YOUR_REPOSITORY_URL
cd agentic-ai-projects
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it:

```powershell
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file:

```env
GROQ_API_KEY=your_groq_api_key
```

Run the application:

```bash
python main.py
```

## Output

The system generates:

- `chart_v1.png` - Original AI-generated visualization.
- `chart_v2.png` - Improved visualization after AI reflection.

## Future Improvements

- Iterative self-correction.
- Automated chart quality scoring.
- Multiple chart types.
- Interactive Streamlit interface.
- Secure isolated code execution.

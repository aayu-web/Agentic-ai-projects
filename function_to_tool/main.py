
import os
import json
import requests
import qrcode

from datetime import datetime
from dotenv import load_dotenv
from groq import Groq
from qrcode.image.styledpil import StyledPilImage


load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

MODEL = "openai/gpt-oss-120b"


def get_current_time():
    """Returns the current local time."""
    return datetime.now().strftime("%H:%M:%S")


def get_weather_from_ip():
    """Gets current, high and low temperatures in Fahrenheit for the user's approximate IP location."""

    location = requests.get(
        "https://ipinfo.io/json",
        timeout=10
    )
    location.raise_for_status()

    lat, lon = location.json()["loc"].split(",")

    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m",
        "daily": "temperature_2m_max,temperature_2m_min",
        "temperature_unit": "fahrenheit",
        "timezone": "auto"
    }

    response = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params=params,
        timeout=15
    )
    response.raise_for_status()

    weather = response.json()

    return (
        f"Current: {weather['current']['temperature_2m']}°F, "
        f"High: {weather['daily']['temperature_2m_max'][0]}°F, "
        f"Low: {weather['daily']['temperature_2m_min'][0]}°F"
    )


def write_txt_file(file_path: str, content: str):
    """Writes content into a text file inside the outputs folder."""

    os.makedirs("outputs", exist_ok=True)

    filename = os.path.basename(file_path)

    if not filename.endswith(".txt"):
        filename += ".txt"

    output_path = os.path.join("outputs", filename)

    with open(output_path, "w", encoding="utf-8") as file:
        file.write(content)

    return f"File successfully created: {output_path}"


def generate_qr_code(
    data: str,
    filename: str,
    image_path: str = None
):
    """Generates a QR code from text or URL, optionally embedding a logo."""

    os.makedirs("outputs", exist_ok=True)

    qr = qrcode.QRCode(
        error_correction=qrcode.constants.ERROR_CORRECT_H
    )

    qr.add_data(data)
    qr.make(fit=True)

    if image_path:
        if not os.path.exists(image_path):
            raise FileNotFoundError(
                f"Logo not found: {image_path}"
            )

        img = qr.make_image(
            image_factory=StyledPilImage,
            embedded_image_path=image_path
        )
    else:
        img = qr.make_image(
            fill_color="black",
            back_color="white"
        )

    output_file = os.path.join(
        "outputs",
        os.path.basename(filename)
    )

    if not output_file.lower().endswith(".png"):
        output_file += ".png"

    img.save(output_file)

    return f"QR code successfully saved: {output_file}"


tools = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Returns the current local time.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather_from_ip",
            "description": "Gets current, high and low temperatures in Fahrenheit for the user's approximate location.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "write_txt_file",
            "description": "Creates a text file with the specified filename and content.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "Name of the text file."
                    },
                    "content": {
                        "type": "string",
                        "description": "Content to write inside the file."
                    }
                },
                "required": ["file_path", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "generate_qr_code",
            "description": "Generates a QR code from text or URL, optionally embedding a logo.",
            "parameters": {
                "type": "object",
                "properties": {
                    "data": {
                        "type": "string",
                        "description": "URL or text to encode."
                    },
                    "filename": {
                        "type": "string",
                        "description": "Output QR code filename."
                    },
                    "image_path": {
                        "type": ["string", "null"],
                        "description": "Optional local logo image path."
                    }
                },
                "required": ["data", "filename"]
            }
        }
    }
]


available_functions = {
    "get_current_time": get_current_time,
    "get_weather_from_ip": get_weather_from_ip,
    "write_txt_file": write_txt_file,
    "generate_qr_code": generate_qr_code
}


def run_agent(prompt):

    messages = [
        {
            "role": "user",
            "content": prompt
        }
    ]

    for _ in range(10):

        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )

        assistant_message = response.choices[0].message

        messages.append(assistant_message)

        if not assistant_message.tool_calls:
            print("\nAGENT RESPONSE:")
            print(assistant_message.content)
            return assistant_message.content

        for tool_call in assistant_message.tool_calls:

            function_name = tool_call.function.name

            arguments = json.loads(
                tool_call.function.arguments
            )

            print(f"\nTool called: {function_name}")
            print(f"Arguments: {arguments}")

            function = available_functions.get(function_name)

            if function is None:
                result = f"Error: Unknown tool {function_name}"

            else:
                try:
                    result = function(**arguments)
                except Exception as e:
                    result = f"Tool execution failed: {str(e)}"

            print(f"Tool result: {result}")

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(result)
            })

    return "Maximum tool execution turns reached."


if __name__ == "__main__":

    print("Groq client initialized successfully!")

    run_agent(
        "What time is it right now?"
    )
run_agent("Get the current weather for my location.")
run_agent(
    "Create a file called reminders.txt "
    "with the reminder to call Daniel tomorrow at 7 PM."
)
run_agent(
    "Generate a QR code for https://www.deeplearning.ai "
    "and save it as dl_qr_code."
)
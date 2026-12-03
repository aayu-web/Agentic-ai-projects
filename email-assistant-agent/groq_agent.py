import os 
import json 
from dotenv import load_dotenv
from groq import Groq 
import emails_tools
load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

MODEL = "openai/gpt-oss-120b"

tools = [
    {
        "type": "function",
        "function": {
            "name": "list_all_emails",
            "description": "Get all emails from the database.",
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
            "name": "list_unread_emails",
            "description": "Get all unread emails.",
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
            "name": "search_emails",
            "description": "Search emails by sender, recipient, subject or body.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Text to search for."
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "filter_emails",
            "description": "Filter emails using recipient, sender, subject or read status.",
            "parameters": {
                "type": "object",
                "properties": {
                    "recipient": {"type": "string"},
                    "sender": {"type": "string"},
                    "subject": {"type": "string"},
                    "is_read": {"type": "integer", "enum": [0, 1]}
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_email",
            "description": "Get one email using its ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "email_id": {"type": "integer"}
                },
                "required": ["email_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "mark_email_as_read",
            "description": "Mark an email as read using its ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "email_id": {"type": "integer"}
                },
                "required": ["email_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "mark_email_as_unread",
            "description": "Mark an email as unread using its ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "email_id": {"type": "integer"}
                },
                "required": ["email_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "send_email",
            "description": "Create an email record in the local database. This does not send a real email.",
            "parameters": {
                "type": "object",
                "properties": {
                    "sender": {"type": "string"},
                    "recipient": {"type": "string"},
                    "subject": {"type": "string"},
                    "body": {"type": "string"}
                },
                "required": ["sender", "recipient", "subject", "body"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "delete_email",
            "description": "Permanently delete an email from the local database using its ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "email_id": {"type": "integer"}
                },
                "required": ["email_id"]
            }
        }
    }
]

available_functions = {
    "list_all_emails": emails_tools.list_all_emails,
    "list_unread_emails": emails_tools.list_unread_emails,
    "search_emails": emails_tools.search_emails,
    "filter_emails": emails_tools.filter_emails,
    "get_email": emails_tools.get_email,
    "mark_email_as_read": emails_tools.mark_email_as_read,
    "mark_email_as_unread": emails_tools.mark_email_as_unread,
    "send_email": emails_tools.send_email,
    "delete_email": emails_tools.delete_email
}

def run_agent(user_message):

    messages = [
        {
            "role": "system",
            "content": """
            You are an intelligent email assistant.

            Help users manage their emails using the available tools.

            Understand the user's request and select the appropriate tool.

            Rules:
            - Never invent email details.
            - Use the database tools to retrieve actual email information.
            - Ask for missing information when necessary.
            - Only delete emails when the user clearly requests deletion.
            - Only create an email when the user clearly requests it
              and provides all required details.
            - Sending an email only creates a record in the local
              database. It does not send a real email.
            """
        },
        {
            "role": "user",
            "content": user_message
        }
    ]

    for _ in range(5):

        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )

        assistant_message = response.choices[0].message

        messages.append(
            assistant_message.model_dump(exclude_none=True)
        )

        if not assistant_message.tool_calls:
            return assistant_message.content or ""

        for tool_call in assistant_message.tool_calls:

            function_name = tool_call.function.name
            arguments = json.loads(
                tool_call.function.arguments
            )

            print(f"\nTool called: {function_name}")
            print(f"Arguments: {arguments}")

            function = available_functions.get(function_name)

            if function is None:
                result = {"error": "Unknown function"}
            else:
                try:
                    result = function(**arguments)
                except Exception as e:
                    result = {"error": str(e)}

            print(f"Tool result: {result}")

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result, default=str)
            })

    return "Maximum tool execution rounds reached."

if __name__ == "__main__":

    print("=" * 50)
    print("       GROQ EMAIL ASSISTANT")
    print("=" * 50)

    while True:

        user_input = input("\nYou: ")

        if user_input.lower() in ["exit", "quit", "bye"]:
            print("Email Assistant: Goodbye!")
            break

        response = run_agent(user_input)

        print("\nEmail Assistant:", response)

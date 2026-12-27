from model_options import completion_options
from datetime import datetime
import random
import secrets
import string
import os
import json
from mcp.types import Tool
from dotenv import load_dotenv

from openai import OpenAI

load_dotenv()

client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))

def get_current_date():
    """Return the current date in the format YYYY-MM-DD"""
    return datetime.now().strftime("%Y-%m-%d")

def get_current_time():
    """Return the current time in the format dd-mm-yyyy:HH:MM:SS"""
    return datetime.now().strftime("%d-%m-%Y %H:%M:%S %p")

def get_current_day():
    """Return the current day of the week"""
    return datetime.now().strftime("%A")

def roll_dice(count=1, sides=6):
    """Roll one or more dice. Defaults to a single six-sided die."""
    count = max(1, min(int(count), 20))
    sides = max(2, min(int(sides), 100))
    return [random.randint(1, sides) for _ in range(count)]

def generate_password(length=12):
    """Generate a random password of the requested length."""
    length = max(4, min(int(length), 64))
    characters = string.ascii_letters + string.digits + string.punctuation
    return ''.join(secrets.choice(characters) for _ in range(length))

def read_text_file(file_path):
    """Read the contents of a text file."""
    try:
        with open(file_path, 'r') as file:
            return file.read()
    except FileNotFoundError:
        return f"File not found: {file_path}"
    except Exception as e:
        return f"Error reading file: {e}"


def build_tool_descriptions(tools: list[Tool]) -> str:
    """Build tool descriptions for the tools available on the MCP server."""

    descriptions = ""

    for tool in tools:
        descriptions += f"Tool: {tool.name}\n Description: {tool.description}\nInputs: {tool.input_schema}\n"

    return descriptions

async def planner(user_request: str, tool_descriptions: str) -> dict:
    """Planner chooses a tool to use based on the user request and the tool descriptions."""
    prompt = f"""
    You are a AI Agent planner that chooses a tool to use based on the user request and the tool descriptions.
    User Request: {user_request}
    Tool Descriptions: {tool_descriptions}
    Instructions:
    - Choose the tool to use.
    - Return JSON only: {{"tool":"tool_name","arguments":{{}}}}. Include requested tool inputs.
    - If no tool is suitable, set the tool field to "no_tool".
    - For no_tool use an empty arguments object.
    """

    response = client.chat.completions.create(
        **completion_options(),
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": prompt},
        ],
    )
    action = json.loads(response.choices[0].message.content.rsplit("</think>", 1)[-1])
    if (not isinstance(action, dict) or not isinstance(action.get("tool"), str)
            or not isinstance(action.get("arguments"), dict)):
        raise ValueError("Expected a tool and arguments")
    return action


async def generate_response(user_request: str, tool_result: str) -> str:
    """Generate a response to the user request based on the tool result."""

    prompt = f"""
    You are a AI Agent that generates a response to the user request based on the tool result.
    User Request: {user_request}
    Tool Result: {tool_result}
    Instructions:
    - Answer the user request based on the tool result.
    - Answer in a friendly and helpful tone.
    """

    response = client.chat.completions.create(
        **completion_options(),
        messages=[
            {"role": "system", "content": prompt},
        ],
    )
    return response.choices[0].message.content.rsplit("</think>", 1)[-1].strip()
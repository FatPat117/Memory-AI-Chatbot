from datetime import datetime
import random
import secrets
import string
import os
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
        descriptions += f"Tool: {tool.name}\n Description: {tool.description}\n"

    return descriptions

async def planner(user_request: str, tool_descriptions: str) -> str:
    """Planner chooses a tool to use based on the user request and the tool descriptions."""
    prompt = f"""
    You are a AI Agent planner that chooses a tool to use based on the user request and the tool descriptions.
    User Request: {user_request}
    Tool Descriptions: {tool_descriptions}
    Instructions:
    - Choose the tool to use.
    - Return the tool name only as a string.
    - If no tool is suitable, return "no_tool".
    - Do not explain your reasoning, just return the tool name.
    """

    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=[
            {"role": "system", "content": prompt},
        ],
    )
    choice = (response.choices[0].message.content or "no_tool").strip()
    # Qwen may add extra lines. The tool name is the last non-empty line.
    lines = [line.strip().strip("`\"'") for line in choice.splitlines() if line.strip()]
    return lines[-1] if lines else "no_tool"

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
        model=os.getenv("MODEL"),
        messages=[
            {"role": "system", "content": prompt},
        ],
    )
    return response.choices[0].message.content
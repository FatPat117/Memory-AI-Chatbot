from model_options import completion_options
import json
import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))


def planner(state, tools):
    """Select one available tool with arguments, or finish."""
    available = [
        (tool.name, tool.description, tool.input_schema) for tool in tools
    ]
    prompt = """
Choose one tool for the request. Use its input schema to provide arguments.
Do not repeat a successful action. Use observations to decide what is missing.
When done or no tool applies, return {"tool":"FINISH","arguments":{}}.
Choose a pending task by its zero-based index in tasks. Include the index as task_id.
Otherwise return {"task_id":0,"tool":"tool_name","arguments":{}}.
"""
    response = client.chat.completions.create(
        **completion_options(),
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": prompt + f"Tools: {available}"},
            {"role": "user", "content": json.dumps(state)},
        ],
    )
    return json.loads(response.choices[0].message.content.rsplit("</think>", 1)[-1])

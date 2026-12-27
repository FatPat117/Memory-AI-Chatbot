from model_options import completion_options
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY"),
)


def decompose_task(user_request):
    """Break the user's request into smaller tasks, in execution order."""

    prompt = f"""
You are an AI task planner. Break the user's request into smaller tasks.

Return one short task per line in execution order without numbering.
For introductions, greetings, memory questions or general questions
that require no tool, return only NONE.
User Request:
{user_request}
"""

    response = client.chat.completions.create(
        **completion_options(),
        messages=[{"role": "user", "content": prompt}],
    )

    result = response.choices[0].message.content.rsplit("</think>", 1)[-1].strip()

    tasks = []

    for line in result.splitlines():
        line = line.strip()

        if line and line.upper() not in {"NONE", "FINISH"}:
            tasks.append(line)

    return tasks

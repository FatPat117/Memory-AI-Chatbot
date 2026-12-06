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

CRITICAL RULES:
Return NO tasks (or "NONE") if the user request belongs to any of the following categories:
1. Greeting or casual conversation (e.g., "Hello", "Hi", "How are you?", "Goodbye", etc.)
2. Introductions or personal introductions (e.g., "My name is John Doe", "I'm from New York", etc.)
3. Memory questions about past interactions (e.g., "What did we talk about last time?", "What did you tell me about your family?", etc.)
4. General klnowledge/Q&A questions that can be answered directly using conversation memory, standard knowledge, or if tasks list in empty/NONE, response ONLY with: FINISH
5. If the user request is a simple question that can be answered directly using conversation memory, standard knowledge, or if tasks list in empty/NONE, response ONLY with: FINISH
User Request:
{user_request}
"""

    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=[{"role": "user", "content": prompt}],
    )

    result = response.choices[0].message.content.strip()

    tasks = []

    for line in result.splitlines():
        line = line.strip()

        if line:
            tasks.append(line)

    return tasks

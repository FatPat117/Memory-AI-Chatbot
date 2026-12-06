import sys
from pathlib import Path

# Running `python agent/runner.py` only puts agent/ on sys.path.
# The project root holds mcp_client.py and the agent package.
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from openai import OpenAI
from dotenv import load_dotenv
import os
import asyncio

from mcp_client import (
    connect,
    disconnect_from_mcp_server,
    discover_tools,
)

from agent.planner import planner
from agent.executor import execute_action
from agent.loop import run_agent_loop

load_dotenv()

#Create a client communicate with Ollama API
client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))


def format_answer(state):
    """Format the answer."""
    prompt = f"""
    You are a helpful assistant that formats the final answer based on the user's request and the completed actions and observations.
    User Request: {state["user_request"]}
    Actions performed: {state["actions"]}
    Observations: {state["observations"]}
    Relevant Previous Memories: {state["memories"]}
    Tasks: {state["tasks"]}
    Answer the user naturally and in a way that is easy to understand.
    Use the relevant previous memories to answer the user's request.
    Do not mention the tools or the actions performed in your answer.
    Do not mention the observations in your answer.
    Do not mention the user request in your answer.
    Do not mention the completed actions in your answer.
    Do not mention the observations in your answer.
    Do not mention the user request in your answer.
    Do not mention the completed actions in your answer.
    Do not mention the observations in your answer.
    Do not mention the user request in your answer.
    """

    response = client.chat.completions.create(model=os.getenv("MODEL"), messages=[{"role": "user", "content": prompt}])
    return response.choices[0].message.content.strip()

from openai import OpenAI
from dotenv import load_dotenv
import json
import os

#Load Configuration file object from env
load_dotenv()

#Create a client communicate with Ollama API
client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))


def build_tool_descriptions(tools):
    """Build the tool descriptions."""
    descriptions = ""
    for tool in tools:
        descriptions += f"Tool: {tool.name}\nDescription: {tool.description}\n"
    return descriptions


def planner(state, tools):
    """Plan the next action."""

    #Build the tool descriptions
    tool_descriptions = build_tool_descriptions(tools)
    system_prompt = f"""
    You are a helpful AI Planner Agent.
    Your Job is to decide ONLY the next action to take based on the user's request and the available tools and tasks.
    User Request: {state["user_request"]}
    Tasks: {state["tasks"]}
    Completed Actions: {state["actions"]}
    Previous Observations: {state["observations"]}
    Intermediate Results: {state["results"]}
    Relevant Previous Memories: {state["memories"]}
    Available Tools:
    {tool_descriptions}
    Rules:
    1. Choose only ONE next action that is the task where the status is "pending"
    2. Select the best available tool to complete the task.
    3. Do not select a task where the status is "completed"
    4. Never repeat an action that has already been completed
    5. Use the observations and memories to decide what is still required to complete the user's request
    6. If an action is failed, reconsider the plan and select a new action.
    7. If all tasks are completed, return "FINISH"
    8. Return exactly: 
    TASK: <task_name>
    TOOL: <tool_name>
    as a string
    9. Do not include any other text or comments in your response
    """
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": state["user_request"]}
    ]
    response = client.chat.completions.create(model=os.getenv("MODEL"), messages=messages)
    action = response.choices[0].message.content.strip()
    return action
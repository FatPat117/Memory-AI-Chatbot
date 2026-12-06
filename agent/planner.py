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
    1. IF the request can be answered directly using conversation memory, standard knowledge, or if tasks list in empty/NONE, response ONLY with: FINISH
    2. IF a tool is required to complete the  pending task, select the best available tool to complete the task and respond strictly in this format:
    TASK: <task_name>
    TOOL: <tool_name>
    exact tool name from the available tools list
    as a string with no other text or comments
    3. NEVER output "TOOL:none" or invent tool names. If no valid tool is available, respond with: FINISH
    4. Do not include any other text or comments in your response
    5. If the user request is a simple question that can be answered directly using conversation memory, standard knowledge, or if tasks list in empty/NONE, response ONLY with: FINISH
    6. Do not repeat the same task or tool in consecutive responses.
    7. If all tasks are completed, response ONLY with: FINISH
    8. If an action is failed, reconsider the plan and select a new action.

    """
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": state["user_request"]}
    ]
    response = client.chat.completions.create(model=os.getenv("MODEL"), messages=messages)
    action = response.choices[0].message.content.strip()
    return action
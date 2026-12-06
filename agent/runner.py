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
from agent.answer import format_answer
from memory import create_database
load_dotenv()

#Create a client communicate with Ollama API
client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))


async def main():
    
    #Step 1 Connect to the MCP server.
    # connect() defaults to the local stdio server. An unset env var is None,
    # and passing None overrides that default.
    server = os.getenv("MCP_SERVER_URL")
    mcp_client = await connect(server) if server else await connect()

    #Step 2 Discover the tools available on the MCP server
    tools = await discover_tools(mcp_client)
    
    print()
    print("Tools available: ", tools)
    print()

    user_request = input("Enter your request: ")


    #Step 3 Run the agent loop
    state = await run_agent_loop(user_request, planner, execute_action, format_answer, tools, mcp_client)

    print()
    print("Final Answer: ", state["final_answer"])
    print()

    #Step 4 Disconnect from the MCP server
    await disconnect_from_mcp_server(mcp_client)

if __name__ == "__main__":
    create_database()
    asyncio.run(main())
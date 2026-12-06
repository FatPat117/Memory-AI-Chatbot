from openai import OpenAI
from dotenv import load_dotenv
import asyncio
import os

from mcp_client import connect, discover_tools, execute_tool, disconnect_from_mcp_server
from tools import build_tool_descriptions, planner, generate_response
#Load configuration
load_dotenv()

#Create a client communicate with Ollama API
client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))


async def main() -> None:
    #Step 1 Connect to the Server
    mcp_client = await connect();

    #Step 2 Discover the tools available on the MCP server
    tools = await discover_tools(mcp_client)

    print("Tools:", ", ".join(tool.name for tool in tools))
    
    #Step 3 Build Tool Description
    tool_descriptions = build_tool_descriptions(tools)

    #Step 4 Planner Chooses a Tool To Use
    user_request = input("Enter a request: ")
    tool_name = (await planner(user_request, tool_descriptions)).strip()

    print()
    print("Planner Chose Tool: ", tool_name)


    #Step 5 give the tool the ability to execute the tool
    if tool_name != "no_tool":
        tool_result = await execute_tool(mcp_client, tool_name)
        print("Result:", tool_result)
    else:
        tool_result = "no_tool"
        print("No tool suitable for the user request.")

    #Step 6 Send the result to the user
    final_answer = await generate_response(user_request, str(tool_result))

    print("Final Answer:", final_answer)
    #Step 7 Disconnect from the MCP server
    await disconnect_from_mcp_server(mcp_client)



if __name__ == "__main__":
    asyncio.run(main())
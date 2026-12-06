import asyncio
from mcp_client import *

async def main() -> None:
    client = await connect()
    try:
        tools = await discover_tools(client)
        print("Tools:", ", ".join(tool.name for tool in tools))


        result = await execute_tool(client, "get_current_time")
        print("Result:", result)
    finally:
        await disconnect_from_mcp_server(client)

if __name__ == "__main__":
    asyncio.run(main())
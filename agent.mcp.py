import asyncio

from mcp_client import connect, discover_tools, execute_tool, disconnect_from_mcp_server
from tools import build_tool_descriptions, planner, generate_response


async def main() -> None:
    client = await connect()
    try:
        tools = await discover_tools(client)
        names = [tool.name for tool in tools]
        print("Tools:", ", ".join(names))
        request = input("Enter a request: ")
        action = await planner(request, build_tool_descriptions(tools))
        name = action["tool"]
        if name == "no_tool":
            result = "no_tool"
        elif name in names:
            result = await execute_tool(client, name, action["arguments"])
        else:
            raise ValueError(f"Unknown tool: {name}")
        print("Final Answer:", await generate_response(request, str(result)))
    finally:
        await disconnect_from_mcp_server(client)


if __name__ == "__main__":
    asyncio.run(main())

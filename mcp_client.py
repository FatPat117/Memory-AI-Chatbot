from typing import Any
from mcp.types import Tool
from pathlib import Path

from fastmcp import Client

# mcp.run() in the time server speaks over stdio, so the client starts that file.
SERVER_PATH = Path(__file__).parent / "time-mcp-server" / "server.py"


async def connect(server_path: Path = SERVER_PATH) -> Client:
    """Connect to the MCP Server."""
    client = Client(server_path)
    await client.__aenter__()
    print("Connected to MCP Server.")
    return client


async def disconnect_from_mcp_server(client: Client) -> None:
    """Close the connection opened by connect."""
    await client.__aexit__(None, None, None)
    print("Disconnected from the MCP server.")


async def discover_tools(client: Client) -> list[Tool]:
    """Discover the tools available on the MCP server."""
    return await client.list_tools()

async def execute_tool(client: Client, tool_name: str, *args, **kwargs) -> Any:
    """Execute a tool on the MCP server."""
    return await client.call_tool(tool_name, *args, **kwargs)
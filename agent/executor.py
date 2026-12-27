from mcp_client import execute_tool


async def execute_action(action, state, client):
    result = await execute_tool(client, action["tool"], action["arguments"])
    if getattr(result, "content", None):
        return result.content[0].text
    return str(result)

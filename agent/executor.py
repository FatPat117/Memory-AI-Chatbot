

from mcp_client import discover_tools, execute_tool

async def execute_action(action, state, client):
    """Execute the action."""

    result = await execute_tool(client, action)
    
    #If the result has a content attribute, add it to the state
    if hasattr(result, "content"):
        if result.content: 
            return result.content[0].text

    #If the result does not have a content attribute, return the result as a string
    return str(result)
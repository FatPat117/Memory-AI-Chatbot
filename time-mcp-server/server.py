from datetime import datetime
from fastmcp import FastMCP
import random
import string


mcp = FastMCP(
    "time-mcp-server",
    instructions="A simple MCP server that returns the current time",
    version="1.0.0",
)

@mcp.tool
def get_current_time() -> dict:
    """Return the current date and time"""
    return {
        "time": datetime.now().strftime("%H:%M:%S"),
        "date": datetime.now().strftime("%Y-%m-%d"),
        "day": datetime.now().strftime("%A"),
        "month": datetime.now().strftime("%B"),
        "year": datetime.now().strftime("%Y"),
    }

@mcp.tool
def roll_dice() -> int:
    """Roll a dice and return the result"""
    return random.randint(1, 6)

@mcp.tool
def generate_password(length: int = 12) -> str:
    """Generate a random password"""
    alphabet = string.ascii_letters + string.digits
    return "".join(random.choices(alphabet, k=length))

@mcp.tool
def get_current_weather() -> dict:
    """Get the current weather"""
    return {
        "weather": "sunny",
        "temperature": random.randint(20, 30),
    }

@mcp.tool
def get_current_news() -> dict:
    """Get the current news"""
    return {
        "news": "The news is that the weather is sunny",
    }

if __name__ == "__main__":
    mcp.run()
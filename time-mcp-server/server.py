from datetime import datetime
from fastmcp import FastMCP
import random
import secrets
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
def roll_dice(count: int = 1, sides: int = 6) -> int | list[int]:
    """Roll count dice with the given number of sides, e.g. 3d20."""
    if not 1 <= count <= 20 or not 2 <= sides <= 100:
        raise ValueError("Expected 1-20 dice with 2-100 sides")
    rolls = [random.randint(1, sides) for _ in range(count)]
    return rolls[0] if count == 1 else rolls

@mcp.tool
def generate_password(length: int = 12) -> str:
    """Generate a random password"""
    if not 4 <= length <= 64:
        raise ValueError("Expected a length between 4 and 64")
    alphabet = string.ascii_letters + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(length))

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
from model_options import completion_options
from openai import OpenAI
from dotenv import load_dotenv
from tool_manager import run_selected_tools
from tools import read_text_file
from rag import context_message
import os

#Load Configuration file object from env
load_dotenv()

#Create a client communicate with Ollama API
client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))

# Tells the model which tools exist and when each one should be used.
def choose_tools(user_request):
    """Choose the most appropriate tools based on the user request."""

    planner_prompt = """You are a planner. Read the user's request and choose every tool that is needed to answer it. A request can need more than one tool. If none of the tools apply, choose no tools and leave the request for a normal reply.

Tools you can use:

1. get_current_date
   Returns today's calendar date as YYYY-MM-DD.
   Use this when the user asks for the current date, today's date, or what the date is.

2. get_current_time
   Returns the current local time, including the date, as DD-MM-YYYY HH:MM:SS AM/PM.
   Use this when the user asks for the current time or what time it is.

3. get_current_day
   Returns the current weekday name, such as Monday or Friday.
   Use this when the user asks what day it is, the day of the week, or today's weekday.

4. roll_dice
   Rolls one or more dice and returns each roll. If more than one die is rolled, it also returns the total.
   Use this when the user asks to roll dice, roll a die, or gives dice notation such as d6, 2d6, or 1d20.
   Count defaults to 1 and sides default to 6 when the user does not say otherwise. Count is limited to 1-20 and sides to 2-100.

5. generate_password
   Creates a new random password from letters, digits, and punctuation.
   Use this only when the user asks to generate, create, or make a password or passphrase.
   Length defaults to 12 characters when the user does not give one. Length is limited to 4-64 characters.
   Do not use this tool when the user is only talking about a password they already have.

Reply with JSON only, using this shape: {"tools": ["get_current_date"]}.
List the tool names in the order they should run. If no tool is needed, reply with {"tools": []}."""
    response = client.chat.completions.create(
        **completion_options(),
        messages=[{"role": "system", "content": planner_prompt}, {"role": "user", "content": user_request}],
        response_format={"type": "json_object"},
    )

    return response.choices[0].message.content.rsplit("</think>", 1)[-1].strip()
    
        
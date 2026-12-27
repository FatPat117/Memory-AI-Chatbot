from model_options import completion_options
import os
from openai import OpenAI
from dotenv import load_dotenv

#Load Configuration file object from env
load_dotenv()

#Create a client communicate with Ollama API
client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))

def extract_memory(user_message, assistant_message):
    """Extract the memory from the user and assistant messages."""
    prompt = f"""
    You are a memory extractor. Extract the memory from the user and assistant messages and determine whether
    it contains useful long-term information about the user and assistant.
    User Message: {user_message}
    Assistant Message: {assistant_message}

    Store information only if it will be useful for future interactions with the user.
    Useful information includes:
    - Personal details about the user and assistant
    - Important dates and events
    - Important information about the user and assistant
    - Interesting or noteworthy details about the user and assistant
    - Goals, preferences, and other long-term information about the user and assistant
    - Projects, goals, and other long-term information about the user and assistant
    - skills, interests, and other long-term information about the user and assistant
    - important user facts and information that are relevant to the conversation
    DO NOT store:
    - temporary information that is not relevant to the future interactions with the user
    - current weather, time, date, or other temporary information
    - random calculations or formulas
    - one time responses or information that is not relevant to the future interactions with the user
    - tool results or information that is not relevant to the future interactions with the user
    - casual conversations or small talk
    
    """
    response = client.chat.completions.create(**completion_options(), messages=[
        {"role": "system", "content": "Return only one useful long-term fact or NONE."},
        {"role": "user", "content": prompt},
    ])
    return response.choices[0].message.content.strip()
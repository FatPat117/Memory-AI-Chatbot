import json
import sqlite3
import numpy as np


from openai import OpenAI
from dotenv import load_dotenv
import os

DATABASE = 'memory.db'
#Load Configuration file object from env
load_dotenv()

#Create a client communicate with Ollama API
embedding_client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))


#Create the persistent database connection

def create_database():
    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS memories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_message TEXT,
            assistant_message TEXT,
            embedding TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    connection.commit()
    connection.close()

    return connection


def create_embedding(text):
    """Create a embedding for the given text"""
    response = embedding_client.embeddings.create(
        model=os.getenv("EMBEDDING_MODEL"),
        input=text,
    )
    return response.data[0].embedding

def cosine_similarity(embedding1, embedding2):
    """Calculate the cosine similarity between two embeddings"""
    return np.dot(embedding1, embedding2) / (np.linalg.norm(embedding1) * np.linalg.norm(embedding2))

def save_memory(user_message, assistant_message):
    """Save the memory to the database"""
    embedding = create_embedding(user_message + "\n " +  assistant_message)
    connection = create_database()
    cursor = connection.cursor()
    cursor.execute('''
        INSERT INTO memories (user_message, assistant_message, embedding) VALUES (?, ?, ?)
    ''', (user_message, assistant_message, json.dumps(embedding)))
    connection.commit()
    connection.close()
    return cursor.lastrowid

def search_semantic_memories(query, top_k=3, threshold=0.5):
    """Search for semantic memories based on the query"""
    query_embedding = create_embedding(query)
    connection = create_database()
    cursor = connection.cursor()
    cursor.execute('''
        SELECT user_message, assistant_message, embedding FROM memories WHERE embedding IS NOT NULL
    ''')
    memories = cursor.fetchall()
    connection.close()
    results = []
    for memory in memories:
        memory_embedding = json.loads(memory[2])
        similarity = cosine_similarity(query_embedding, memory_embedding)
        if similarity > threshold:
            results.append((memory[0], memory[1], similarity))
    results.sort(key=lambda x: x[2], reverse=True)
    results = results[:top_k]
    return results

def main():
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

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS semantic_memories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_message TEXT NOT NULL,
            assistant_message TEXT NOT NULL,
            embedding TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    connection.commit()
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
    norm = np.linalg.norm(embedding1) * np.linalg.norm(embedding2)
    return float(np.dot(embedding1, embedding2) / norm) if norm else 0.0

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
        UNION ALL
        SELECT user_message, assistant_message, embedding
        FROM semantic_memories WHERE embedding IS NOT NULL
    ''')
    memories = cursor.fetchall()
    connection.close()
    results = []
    for (user_message, assistant_message, embedding) in memories:
        memory_embedding = json.loads(embedding)
        if len(memory_embedding) != len(query_embedding):
            continue
        similarity = cosine_similarity(query_embedding, memory_embedding)
        if similarity > threshold:
            results.append({"user_message": user_message, "assistant_message": assistant_message, "score": similarity})
    results.sort(key=lambda x: x["score"], reverse=True)
    results = results[:top_k]
    return results


def save_semantic_memory(fact):
    """Save the semantic memory to the database"""
    embedding = create_embedding(fact)
    connection = create_database()
    cursor = connection.cursor()
    cursor.execute('''
        INSERT INTO semantic_memories (user_message, assistant_message, embedding) VALUES (?, ?, ?)
    ''', (fact,"", json.dumps(embedding)))
    connection.commit()
    connection.close()

    
def main():
    pass
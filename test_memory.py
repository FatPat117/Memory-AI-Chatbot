import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

import memory


def fake_embedding(text):
    """Deterministic 3-d embedding so tests do not call the embedding API."""
    lowered = text.lower()
    return [
        1.0 if "python" in lowered else 0.0,
        1.0 if "sql" in lowered else 0.0,
        1.0 if "weather" in lowered else 0.0,
    ]


class MemoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        memory.DATABASE = str(Path(self.tmp.name) / "memory.db")
        self.embedding = patch.object(memory, "create_embedding", side_effect=fake_embedding)
        self.embedding.start()
        self.addCleanup(self.embedding.stop)

    def test_cosine_similarity_identical_vectors(self):
        vector = np.array([1.0, 2.0, 3.0])
        self.assertAlmostEqual(memory.cosine_similarity(vector, vector), 1.0)

    def test_cosine_similarity_orthogonal_vectors(self):
        left = np.array([1.0, 0.0])
        right = np.array([0.0, 1.0])
        self.assertAlmostEqual(memory.cosine_similarity(left, right), 0.0)

    def test_create_database_creates_memories_table(self):
        connection = memory.create_database()
        self.addCleanup(connection.close)
        columns = {
            row[1]
            for row in connection.execute("PRAGMA table_info(memories)").fetchall()
        }
        self.assertEqual(
            columns,
            {"id", "user_message", "assistant_message", "embedding", "created_at"},
        )

    def test_save_memory_stores_messages_and_embedding(self):
        row_id = memory.save_memory("How do I use Python?", "Start with functions.")
        self.assertEqual(row_id, 1)

        connection = sqlite3.connect(memory.DATABASE)
        self.addCleanup(connection.close)
        user_message, assistant_message, embedding = connection.execute(
            "SELECT user_message, assistant_message, embedding FROM memories WHERE id = ?",
            (row_id,),
        ).fetchone()

        self.assertEqual(user_message, "How do I use Python?")
        self.assertEqual(assistant_message, "Start with functions.")
        self.assertEqual(
            json.loads(embedding),
            fake_embedding("How do I use Python?\n Start with functions."),
        )

    def test_search_returns_closest_memories_above_threshold(self):
        memory.save_memory("How do I use Python?", "Use functions and modules.")
        memory.save_memory("How do I query SQL?", "Use SELECT.")
        memory.save_memory("What is the weather?", "It is sunny.")

        results = memory.search_semantic_memories("python tutorial", top_k=2, threshold=0.5)

        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["user_message"], "How do I use Python?")
        self.assertGreater(results[0]["score"], 0.5)
        self.assertNotIn("embedding", results[0])

    def test_search_respects_top_k_and_sorts_by_score(self):
        memory.save_memory("python", "a")
        memory.save_memory("python sql", "b")
        memory.save_memory("weather", "c")

        results = memory.search_semantic_memories("python sql", top_k=2, threshold=0.0)

        self.assertEqual(
            [item["assistant_message"] for item in results],
            ["b", "a"],
        )
        self.assertGreaterEqual(results[0]["score"], results[1]["score"])

    def test_fact_and_conversation_share_the_search_index(self):
        memory.save_memory("SQL", "SQL")
        memory.save_semantic_memory("Learning Python")
        results = memory.search_semantic_memories("python")
        self.assertEqual([r["user_message"] for r in results], ["Learning Python"])
        self.assertEqual(len(memory.search_semantic_memories("python sql")), 2)

    def test_search_returns_empty_when_nothing_passes_threshold(self):
        memory.save_memory("What is the weather?", "It is sunny.")
        results = memory.search_semantic_memories("python tutorial", threshold=0.9)
        self.assertEqual(results, [])


if __name__ == "__main__":
    unittest.main()

# memory.py
"""
Memory systems for the AgentFly prototype.

This module implements the three types of memory required by the agent:
1.  CaseMemory: Stores and retrieves past cases (task, summary, outcome) using a
    vector database (FAISS) for similarity search and SQLite for metadata.
2.  SubtaskMemory: Tracks the status of subtasks for a given task execution.
3.  ToolMemory: Logs every tool call, its parameters, and the outcome.
"""

import sqlite3
import time
import json
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

# --- Configuration ---
DB_FILE = "agentfly_memory.db"
FAISS_INDEX_FILE = "case_memory.faiss"
EMBEDDING_DIM = 384  # Based on the 'all-MiniLM-L6-v2' model

class ToolMemory:
    """Logs tool usage to an SQLite database."""
    def __init__(self, db_path=DB_FILE):
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        self._create_table()

    def _create_table(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS tool_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL,
                tool_name TEXT,
                params TEXT,
                result_digest TEXT,
                latency REAL
            )
        """)
        self.conn.commit()

    def log_tool_use(self, tool_name: str, params: dict, result: str, latency: float):
        """Logs a single tool invocation."""
        param_str = json.dumps(params)
        # Create a short digest of the result to avoid storing large text blobs
        result_digest = (result[:100] + '...') if len(result) > 100 else result

        self.cursor.execute("""
            INSERT INTO tool_logs (timestamp, tool_name, params, result_digest, latency)
            VALUES (?, ?, ?, ?, ?)
        """, (time.time(), tool_name, param_str, result_digest, latency))
        self.conn.commit()
        print(f"INFO: Logged tool call: {tool_name}")

class SubtaskMemory:
    """Tracks subtask status in an SQLite database."""
    def __init__(self, db_path=DB_FILE):
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        self._create_table()

    def _create_table(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS subtasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT,
                subtask_id INTEGER,
                description TEXT,
                status TEXT
            )
        """)
        self.conn.commit()

    def add_subtask(self, run_id: str, subtask_id: int, description: str):
        """Adds a new subtask in 'pending' state."""
        self.cursor.execute("""
            INSERT INTO subtasks (run_id, subtask_id, description, status)
            VALUES (?, ?, ?, 'pending')
        """, (run_id, subtask_id, description))
        self.conn.commit()

    def update_subtask_status(self, run_id: str, subtask_id: int, status: str):
        """Updates the status of a subtask (e.g., running, done, error)."""
        self.cursor.execute("""
            UPDATE subtasks SET status = ? WHERE run_id = ? AND subtask_id = ?
        """, (status, run_id, subtask_id))
        self.conn.commit()
        print(f"INFO: Updated subtask {subtask_id} for run {run_id} to {status}")

class CaseMemory:
    """Manages case histories using FAISS for vectors and SQLite for metadata."""
    def __init__(self, db_path=DB_FILE, index_path=FAISS_INDEX_FILE):
        # Initialize Sentence Transformer model for embeddings
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        self.index_path = index_path
        self.db_path = db_path

        # Setup FAISS index
        try:
            self.index = faiss.read_index(self.index_path)
            print("INFO: Loaded FAISS index from file.")
        except RuntimeError:
            self.index = faiss.IndexFlatL2(EMBEDDING_DIM)
            print("INFO: Created new FAISS index.")

        # Setup SQLite database for metadata
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()
        self._create_table()

    def _create_table(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS cases (
                id INTEGER PRIMARY KEY, -- This ID will match the FAISS index ID
                task_description TEXT,
                summary TEXT,
                status TEXT, -- 'success' or 'failure'
                score REAL
            )
        """)
        self.conn.commit()

    def add_case(self, task_description: str, summary: str, status: str):
        """Adds a new case to memory."""
        # 1. Generate embedding
        embedding = self.model.encode([summary])[0].astype('float32')
        embedding = np.expand_dims(embedding, axis=0)

        # 2. Add to FAISS index
        new_id = self.index.ntotal
        self.index.add(embedding)
        faiss.write_index(self.index, self.index_path) # Persist index

        # 3. Add metadata to SQLite
        # The score is a simple heuristic for this PoC
        score = 1.0 if status == 'success' else 0.0
        self.cursor.execute("""
            INSERT INTO cases (id, task_description, summary, status, score)
            VALUES (?, ?, ?, ?, ?)
        """, (new_id, task_description, summary, status, score))
        self.conn.commit()
        print(f"INFO: Added new case {new_id} to memory with status '{status}'.")

    def find_similar_cases(self, task_description: str, k: int = 3) -> list:
        """Finds the top k similar cases from memory."""
        if self.index.ntotal == 0:
            return []

        # 1. Generate embedding for the new task
        query_embedding = self.model.encode([task_description])[0].astype('float32')
        query_embedding = np.expand_dims(query_embedding, axis=0)

        # 2. Search FAISS index
        distances, indices = self.index.search(query_embedding, k=min(k, self.index.ntotal))

        # 3. Retrieve metadata from SQLite
        if indices[0].size == 0:
            return []

        case_ids = tuple(int(i) for i in indices[0])

        # Use parameter substitution to avoid syntax errors with tuples (e.g., `(1,)`)
        placeholders = ','.join('?' for _ in case_ids)
        query = f"""
            SELECT id, task_description, summary, status, score
            FROM cases WHERE id IN ({placeholders})
        """
        self.cursor.execute(query, case_ids)

        # Add distance to the result
        results = self.cursor.fetchall()
        cases = []
        for i, row in enumerate(results):
            case_id = row[0]
            idx_in_faiss = np.where(indices[0] == case_id)[0][0]
            cases.append({
                "id": row[0],
                "task_description": row[1],
                "summary": row[2],
                "status": row[3],
                "score": row[4],
                "similarity": 1 / (1 + distances[0][idx_in_faiss]) # Inverse distance as similarity
            })

        # Sort by score and similarity
        cases.sort(key=lambda x: (x['score'], x['similarity']), reverse=True)
        print(f"INFO: Found {len(cases)} similar cases for the task.")
        return cases

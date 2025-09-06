# tests/test_memory.py
import unittest
import os
import sqlite3
import numpy as np
from memory import ToolMemory, SubtaskMemory, CaseMemory

TEST_DB = "test_agentfly_memory.db"
TEST_FAISS_INDEX = "test_case_memory.faiss"

class TestMemorySystems(unittest.TestCase):

    def setUp(self):
        """Set up a clean environment for each test."""
        # Clean up any previous test files
        if os.path.exists(TEST_DB):
            os.remove(TEST_DB)
        if os.path.exists(TEST_FAISS_INDEX):
            os.remove(TEST_FAISS_INDEX)

        self.tool_memory = ToolMemory(db_path=TEST_DB)
        self.subtask_memory = SubtaskMemory(db_path=TEST_DB)
        # Suppress the model loading output for cleaner test logs
        self.case_memory = CaseMemory(db_path=TEST_DB, index_path=TEST_FAISS_INDEX)

    def tearDown(self):
        """Clean up the environment after each test."""
        # Close connections if they are open
        if hasattr(self.tool_memory, 'conn'):
            self.tool_memory.conn.close()
        if hasattr(self.subtask_memory, 'conn'):
            self.subtask_memory.conn.close()
        if hasattr(self.case_memory, 'conn'):
            self.case_memory.conn.close()

        if os.path.exists(TEST_DB):
            os.remove(TEST_DB)
        if os.path.exists(TEST_FAISS_INDEX):
            os.remove(TEST_FAISS_INDEX)

    def test_tool_memory_log(self):
        """Test logging a tool call."""
        self.tool_memory.log_tool_use("web_search", {"query": "test"}, "result", 0.1)

        conn = sqlite3.connect(TEST_DB)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM tool_logs")
        log = cursor.fetchone()
        conn.close()

        self.assertIsNotNone(log)
        self.assertEqual(log[2], "web_search")
        self.assertEqual(log[3], '{"query": "test"}')

    def test_subtask_memory(self):
        """Test adding and updating subtasks."""
        run_id = "test_run_123"
        self.subtask_memory.add_subtask(run_id, 1, "description")

        conn = sqlite3.connect(TEST_DB)
        cursor = conn.cursor()
        cursor.execute("SELECT status FROM subtasks WHERE run_id = ?", (run_id,))
        status = cursor.fetchone()[0]
        self.assertEqual(status, "pending")

        self.subtask_memory.update_subtask_status(run_id, 1, "done")
        cursor.execute("SELECT status FROM subtasks WHERE run_id = ?", (run_id,))
        status = cursor.fetchone()[0]
        self.assertEqual(status, "done")
        conn.close()

    def test_case_memory_add_and_find(self):
        """Test adding a case and finding it."""
        task_desc = "What is the weather in London?"
        summary = "The weather is sunny."

        # Add a case
        self.case_memory.add_case(task_desc, summary, "success")

        # Check if it was added to FAISS index
        self.assertEqual(self.case_memory.index.ntotal, 1)

        # Check if it was added to SQLite
        conn = sqlite3.connect(TEST_DB)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM cases")
        case_data = cursor.fetchone()
        conn.close()
        self.assertIsNotNone(case_data)
        self.assertEqual(case_data[1], task_desc)

        # Find the case by searching for the text that was embedded (the summary)
        similar_cases = self.case_memory.find_similar_cases(summary, k=1)
        self.assertEqual(len(similar_cases), 1)
        self.assertEqual(similar_cases[0]['task_description'], task_desc)
        # The similarity for a near-identical query should be very high
        self.assertGreater(similar_cases[0]['similarity'], 0.99)

if __name__ == '__main__':
    unittest.main()

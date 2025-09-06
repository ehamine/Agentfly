# tests/test_planner.py
import unittest
from unittest.mock import MagicMock
from planner import Planner

class TestPlanner(unittest.TestCase):

    def setUp(self):
        """Set up a mock case memory for the planner."""
        self.mock_case_memory = MagicMock()
        self.planner = Planner(self.mock_case_memory)

    def test_create_plan_simple_qa(self):
        """Test plan generation for a simple question."""
        self.mock_case_memory.find_similar_cases.return_value = []
        task = "What is the capital of France?"
        plan = self.planner.create_plan(task)

        self.assertEqual(len(plan['subtasks']), 1)
        self.assertEqual(plan['subtasks'][0]['tool'], 'web_search')
        self.assertEqual(plan['subtasks'][0]['params']['query'], task)

    def test_create_plan_deep_research(self):
        """Test plan generation for a multi-step research task."""
        self.mock_case_memory.find_similar_cases.return_value = []
        task = "Explain python async and provide a code example"
        plan = self.planner.create_plan(task)

        self.assertEqual(len(plan['subtasks']), 2)
        self.assertEqual(plan['subtasks'][0]['tool'], 'web_search')
        self.assertEqual(plan['subtasks'][1]['tool'], 'python_repl')

    def test_create_plan_for_failure(self):
        """Test plan generation for a task designed to fail."""
        self.mock_case_memory.find_similar_cases.return_value = []
        task = "fail this task"
        plan = self.planner.create_plan(task)

        self.assertEqual(len(plan['subtasks']), 1)
        self.assertEqual(plan['subtasks'][0]['tool'], 'non_existent_tool')

    def test_create_plan_with_similar_case(self):
        """Test that the planner calls the case memory."""
        mock_case = {
            "id": 1,
            "task_description": "What is the capital of Germany?",
            "summary": "The capital is Berlin.",
            "status": "success",
            "score": 1.0,
            "similarity": 0.95
        }
        self.mock_case_memory.find_similar_cases.return_value = [mock_case]

        task = "What is the capital of France?"
        self.planner.create_plan(task)

        # Verify that find_similar_cases was called with the correct task description
        self.mock_case_memory.find_similar_cases.assert_called_once_with(task, k=1)

if __name__ == '__main__':
    unittest.main()

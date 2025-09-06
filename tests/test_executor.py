# tests/test_executor.py
import unittest
from unittest.mock import MagicMock, patch
from executor import Executor

class TestExecutor(unittest.TestCase):

    def setUp(self):
        """Set up mock memory and tool registry for the executor."""
        self.mock_tool_memory = MagicMock()
        self.mock_subtask_memory = MagicMock()
        self.executor = Executor(self.mock_tool_memory, self.mock_subtask_memory)

    @patch('executor.get_tool')
    def test_execute_plan_success(self, mock_get_tool):
        """Test a successful plan execution."""
        # Mock the tool function
        mock_search = MagicMock(return_value="The capital is Paris.")
        mock_get_tool.return_value = mock_search

        plan = {
            "run_id": "test_success",
            "subtasks": [{
                "id": 1,
                "tool": "web_search",
                "params": {"query": "capital of France"},
                "description": "Search for the capital."
            }]
        }

        status, result = self.executor.execute_plan(plan)

        self.assertEqual(status, 'success')
        self.assertEqual(result, "The capital is Paris.")

        # Verify memory interactions
        self.mock_subtask_memory.add_subtask.assert_called_once()
        self.mock_subtask_memory.update_subtask_status.assert_any_call("test_success", 1, 'running')
        self.mock_subtask_memory.update_subtask_status.assert_any_call("test_success", 1, 'done')
        self.mock_tool_memory.log_tool_use.assert_called_once()

    @patch('executor.get_tool')
    def test_execute_plan_tool_not_found(self, mock_get_tool):
        """Test execution failure when a tool is not found."""
        mock_get_tool.side_effect = ValueError("Tool not found")

        plan = {
            "run_id": "test_tool_fail",
            "subtasks": [{
                "id": 1,
                "tool": "non_existent_tool",
                "params": {},
                "description": "Use a fake tool."
            }]
        }

        status, result = self.executor.execute_plan(plan)

        self.assertEqual(status, 'failure')
        self.assertIn("Tool not found", result)
        self.mock_subtask_memory.update_subtask_status.assert_any_call("test_tool_fail", 1, 'error')

    @patch('executor.get_tool')
    def test_execute_plan_tool_execution_error(self, mock_get_tool):
        """Test execution failure when a tool raises an exception."""
        mock_bad_tool = MagicMock(side_effect=Exception("Something went wrong"))
        mock_get_tool.return_value = mock_bad_tool

        plan = {
            "run_id": "test_exec_fail",
            "subtasks": [{
                "id": 1,
                "tool": "bad_tool",
                "params": {},
                "description": "Use a tool that will fail."
            }]
        }

        status, result = self.executor.execute_plan(plan)

        self.assertEqual(status, 'failure')
        self.assertIn("Fatal error during tool execution", result)
        self.mock_subtask_memory.update_subtask_status.assert_any_call("test_exec_fail", 1, 'error')
        # Check that we still log the failed tool call
        self.mock_tool_memory.log_tool_use.assert_called_once()

if __name__ == '__main__':
    unittest.main()

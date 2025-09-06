# executor.py
"""
The Executor module for AgentFly.

The Executor is responsible for taking a plan from the Planner and executing
its subtasks one by one. It interacts with the tool registry to call the
correct tools and logs all actions to the respective memory modules.
"""

import time
import json
from memory import ToolMemory, SubtaskMemory
from tools import get_tool

class Executor:
    """
    Executes a structured plan by calling tools and logging results.
    """
    def __init__(self, tool_memory: ToolMemory, subtask_memory: SubtaskMemory):
        """
        Initializes the Executor with memory modules.

        Args:
            tool_memory (ToolMemory): For logging tool calls.
            subtask_memory (SubtaskMemory): For tracking subtask status.
        """
        self.tool_memory = tool_memory
        self.subtask_memory = subtask_memory

    def execute_plan(self, plan: dict) -> tuple[str, str]:
        """
        Executes the subtasks defined in a plan sequentially.

        If any subtask fails, the execution is halted, and the status is
        marked as 'failure'.

        Args:
            plan (dict): The plan object from the Planner.

        Returns:
            A tuple containing:
            - str: The final execution status ('success' or 'failure').
            - str: The result of the last successfully executed subtask or an error message.
        """
        run_id = plan.get("run_id", "unknown_run")
        subtasks = plan.get("subtasks", [])

        print(f"\n--- Starting execution for run_id: {run_id} ---")

        # First, register all subtasks
        for subtask in subtasks:
            self.subtask_memory.add_subtask(run_id, subtask['id'], subtask['description'])

        final_result = ""
        for subtask in subtasks:
            subtask_id = subtask['id']
            tool_name = subtask['tool']
            params = subtask['params']

            print(f"-> Executing subtask {subtask_id}: {subtask['description']}")
            self.subtask_memory.update_subtask_status(run_id, subtask_id, 'running')

            try:
                # 1. Get the tool from the registry
                tool_function = get_tool(tool_name)
            except ValueError as e:
                error_message = f"Error: {e}"
                print(error_message)
                self.subtask_memory.update_subtask_status(run_id, subtask_id, 'error')
                return 'failure', error_message

            # 2. Execute the tool and log everything
            start_time = time.time()
            try:
                result = tool_function(**params)
                latency = time.time() - start_time

                self.tool_memory.log_tool_use(tool_name, params, result, latency)

                # Check if the tool itself returned an error message
                if result.lower().startswith("error:"):
                    self.subtask_memory.update_subtask_status(run_id, subtask_id, 'error')
                    print(f"Subtask {subtask_id} failed: {result}")
                    return 'failure', result

                self.subtask_memory.update_subtask_status(run_id, subtask_id, 'done')
                final_result = result
                print(f"Subtask {subtask_id} completed successfully. Result digest: {result[:100]}...")

            except Exception as e:
                latency = time.time() - start_time
                error_message = f"Fatal error during tool execution: {e}"
                self.tool_memory.log_tool_use(tool_name, params, error_message, latency)
                self.subtask_memory.update_subtask_status(run_id, subtask_id, 'error')
                print(f"Subtask {subtask_id} failed with an exception: {e}")
                return 'failure', error_message

        print(f"--- Execution finished for run_id: {run_id} ---")
        return 'success', final_result

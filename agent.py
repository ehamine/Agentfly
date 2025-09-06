# agent.py
"""
The main AgentFly orchestrator.

This module contains the AgentFly class, which integrates the Planner, Executor,
and Memory components into a cohesive system. It manages the primary
"plan -> execute -> learn" loop.
"""

import json
from memory import CaseMemory, SubtaskMemory, ToolMemory
from planner import Planner
from executor import Executor

class AgentFly:
    """
    The main agent class that orchestrates the entire process.
    """
    def __init__(self):
        """
        Initializes all the components of the agent: memory, planner, and executor.
        """
        print("Initializing AgentFly...")
        # 1. Initialize Memory Systems
        self.case_memory = CaseMemory()
        self.subtask_memory = SubtaskMemory()
        self.tool_memory = ToolMemory()

        # 2. Initialize Planner and Executor
        self.planner = Planner(self.case_memory)
        self.executor = Executor(self.tool_memory, self.subtask_memory)
        print("AgentFly initialized successfully.")

    def run_task(self, task_description: str):
        """
        Runs a given task from start to finish, including the learning step.

        Args:
            task_description (str): The high-level task from the user.
        """
        print(f"\n{'='*50}")
        print(f"Received new task: '{task_description}'")
        print(f"{'='*50}")

        # 1. Plan
        plan = self.planner.create_plan(task_description)
        print(f"PLAN: \n{json.dumps(plan, indent=2)}")

        # 2. Execute
        status, final_result = self.executor.execute_plan(plan)
        print(f"\nExecution summary for task: '{task_description}'")
        print(f"  Status: {status.upper()}")
        print(f"  Final Result: {final_result}")

        # 3. Learn
        # In a real system, this summary would be more sophisticated (e.g., LLM-generated).
        summary = f"Task: '{task_description}'. Outcome: {status}. Result: '{final_result[:200]}...'"

        self.case_memory.add_case(
            task_description=task_description,
            summary=summary,
            status=status
        )

        print("\nLearning step complete. Experience stored in case memory.")
        print(f"{'='*50}\n")

# planner.py
"""
The Planner module for AgentFly.

The Planner is responsible for taking a user task and creating a structured,
step-by-step plan for the Executor to follow. It uses a CaseMemory module
to learn from past experiences.
"""

import json
import time
import uuid
from memory import CaseMemory

class Planner:
    """
    Creates execution plans based on user tasks and past cases.
    """
    def __init__(self, case_memory: CaseMemory):
        """
        Initializes the Planner with a reference to the case memory.

        Args:
            case_memory (CaseMemory): An instance of CaseMemory to retrieve
                                      past cases.
        """
        self.case_memory = case_memory

    def create_plan(self, task_description: str) -> dict:
        """
        Generates a structured plan in JSON format.

        The planning logic is as follows:
        1. Search for similar cases in memory.
        2. If a successful, highly similar case is found, adapt its plan (not implemented in PoC).
           For now, we'll just log that we found it.
        3. If not, generate a new plan from scratch using simple heuristics.

        Args:
            task_description (str): The user's request.

        Returns:
            dict: A plan object, ready to be serialized to JSON.
        """
        print(f"INFO: Planning for task: '{task_description}'")

        # 1. Find similar cases
        similar_cases = self.case_memory.find_similar_cases(task_description, k=1)

        # 2. Heuristic-based plan generation (simulating an LLM)
        # In a real system, an LLM would generate this based on the task and similar cases.
        # Here, we use simple keyword matching for the prototype.

        plan = {
            "run_id": f"run-{uuid.uuid4().hex[:8]}",
            "task": task_description,
            "subtasks": []
        }

        if similar_cases and similar_cases[0]['status'] == 'success' and similar_cases[0]['similarity'] > 0.8:
            # In a real system, we might adapt the plan from the successful case.
            # For this PoC, we'll just acknowledge it and create a fresh plan.
            print(f"INFO: Found highly similar successful case (ID: {similar_cases[0]['id']}). Generating a new plan based on heuristics.")

        # Simple heuristic rules for plan generation
        if "capital of" in task_description.lower():
            plan['subtasks'].append({
                "id": 1,
                "tool": "web_search",
                "params": {"query": task_description},
                "description": f"Search the web for the query: '{task_description}'"
            })
        elif "python async" in task_description.lower():
            plan['subtasks'].extend([
                {
                    "id": 1,
                    "tool": "web_search",
                    "params": {"query": "documentation for python async"},
                    "description": "Search for official documentation on Python's asyncio."
                },
                {
                    "id": 2,
                    "tool": "python_repl",
                    "params": {"code": "import asyncio\n\nasync def main():\n    print('Hello from async world!')\n    await asyncio.sleep(0.1)\n\nasyncio.run(main())"},
                    "description": "Write and run a simple async hello world example."
                }
            ])
        elif "fail this task" in task_description.lower():
            plan['subtasks'].append({
                "id": 1,
                "tool": "non_existent_tool", # This will cause a failure
                "params": {"arg": "value"},
                "description": "Attempt to use a tool that does not exist to test failure handling."
            })
        else:
            # Default plan for unknown tasks
            plan['subtasks'].append({
                "id": 1,
                "tool": "web_search",
                "params": {"query": task_description},
                "description": f"Perform a general web search for the task: '{task_description}'"
            })

        print(f"INFO: Generated plan with {len(plan['subtasks'])} subtasks.")
        return plan

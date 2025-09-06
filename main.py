# main.py
"""
Main entry point for the AgentFly prototype.

This script initializes the AgentFly agent and runs a series of predefined
test cases to demonstrate its functionality. It also includes a cleanup
function to reset the agent's memory between runs.
"""

import os
from agent import AgentFly

def cleanup_memory():
    """Removes the database and FAISS index files for a clean run."""
    print("--- Cleaning up previous memory files ---")
    if os.path.exists("agentfly_memory.db"):
        os.remove("agentfly_memory.db")
        print("Removed agentfly_memory.db")
    if os.path.exists("case_memory.faiss"):
        os.remove("case_memory.faiss")
        print("Removed case_memory.faiss")
    print("--- Cleanup complete ---")

def main():
    """
    Main function to run the agent with test cases.
    """
    # Clean up memory from previous runs
    cleanup_memory()

    # Initialize the agent
    agent = AgentFly()

    # --- Test Cases ---

    # 1. SimpleQA Case: A straightforward factual question.
    # The agent should use the web_search tool and succeed.
    task_simple_qa = "What is the capital of France?"
    agent.run_task(task_simple_qa)

    # 2. DeepResearch-like Case: A question requiring multiple steps.
    # The planner should generate a multi-subtask plan.
    task_deep_research = "Explain python async and provide a code example"
    agent.run_task(task_deep_research)

    # 3. Intentional Failure Case: A task designed to fail.
    # The executor should handle the error, and the failure should be logged
    # in the case memory.
    task_failure = "fail this task on purpose"
    agent.run_task(task_failure)

    # 4. Follow-up Question: Ask the same SimpleQA question again.
    # This time, the planner should find the previous successful case.
    print("\n--- Running the same SimpleQA task again to test case memory ---")
    agent.run_task(task_simple_qa)


if __name__ == "__main__":
    main()

# AgentFly: A Memory-Augmented AI Agent Prototype

AgentFly is a functional Python prototype of an AI agent that demonstrates continuous learning through a memory-augmented architecture. It is designed with a clear separation of concerns between planning, execution, and memory management, allowing it to learn from its past successes and failures.

## Architecture

The agent's design is based on the Planner-Executor-Memory model:

-   **Planner**: The "brain" of the agent. It takes a high-level user task, queries the `CaseMemory` for similar past experiences, and generates a structured, step-by-step plan to accomplish the task.
-   **Executor**: The "hands" of the agent. It receives a plan from the Planner and executes each subtask sequentially. It uses a registry of tools (e.g., web search, code execution) to perform actions and meticulously logs every step.
-   **Memory**: The core of the agent's learning capability, composed of three distinct types of memory:
    1.  **Case Memory**: A long-term memory that stores summaries of past tasks (cases). It uses a FAISS vector index for fast similarity search and an SQLite database for storing metadata (e.g., task description, outcome, success score).
    2.  **Subtask Memory**: A short-term memory that tracks the status (`pending`, `running`, `done`, `error`) of each subtask within a single run.
    3.  **Tool Memory**: A detailed log of every tool call, including the tool's name, parameters, result digest, and latency.

## Features

-   **Continuous Learning**: After every task, the agent summarizes the experience and stores it in its `CaseMemory`, allowing it to improve its planning over time.
-   **Modular Design**: The codebase is organized into clear and distinct modules: `planner.py`, `executor.py`, `memory.py`, and `tools.py`.
-   **Extensible Tools**: Comes with a simple tool registry and mock implementations for a web search tool, a PDF parser, and a Python REPL.
-   **Basic Unit Tests**: Includes a suite of unit tests to ensure the core components function correctly.
-   **Minimal Dependencies**: Built with a small set of well-known Python libraries.

## Setup and Installation

To get the prototype running locally, follow these steps.

1.  **Clone the repository (if applicable)**
    ```bash
    git clone <repository-url>
    cd agentfly
    ```

2.  **Create a virtual environment**
    It is highly recommended to use a virtual environment to manage dependencies.
    ```bash
    python -m venv venv
    source venv/bin/activate
    # On Windows, use: venv\Scripts\activate
    ```

3.  **Install dependencies**
    Install all the required packages from the `requirements.txt` file.
    ```bash
    pip install -r requirements.txt
    ```

## How to Run

### Main Demonstration

To run the main demonstration script, which executes the three predefined test cases (SimpleQA, DeepResearch-like, and Intentional Failure), run the following command:

```bash
python main.py
```

This will print detailed logs of the agent's planning, execution, and learning process for each task. It will also automatically clean up memory files (`agentfly_memory.db`, `case_memory.faiss`) at the start of the run.

### Unit Tests

To run the full suite of unit tests, use Python's built-in `unittest` module:

```bash
python -m unittest discover tests
```

All tests should pass, indicating that the core components are working as expected.

## Project Structure

```
.
├── agent.py            # Main AgentFly orchestrator class
├── executor.py         # Executor class for running plans
├── main.py             # Main entry point for demonstration
├── memory.py           # Memory systems (Case, Subtask, Tool)
├── planner.py          # Planner class for creating plans
├── README.md           # This file
├── requirements.txt    # Project dependencies
├── tools.py            # Tool implementations and registry
└── tests/
    ├── test_executor.py
    ├── test_memory.py
    ├── test_planner.py
    └── test_tools.py
```

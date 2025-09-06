# tools.py
"""
Tool implementations for AgentFly.

This module provides a set of tools that the AgentFly executor can use to perform tasks.
Each tool is a simple Python function. The module also includes a registry to easily
access the tools by name.
"""

import io
import sys
from contextlib import redirect_stdout
from pypdf import PdfReader
import requests
from bs4 import BeautifulSoup

def web_search(query: str) -> str:
    """
    Performs a web search using a mock API and returns the text content of the top result.
    For this prototype, it simulates a search and returns a predefined text.
    In a real implementation, this would call a search engine API.
    """
    print(f"INFO: Searching web for '{query}'...")
    try:
        # For this PoC, we'll use a real request to a specific documentation page
        # to simulate a search. This makes the "DeepResearch" case more realistic.
        if "python async" in query.lower():
            url = "https://docs.python.org/3/library/asyncio-task.html"
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')
            return f"Successfully fetched content from {url}. Content: {soup.get_text()[:1000]}..."
        else:
            # Fallback for other queries
            return f"Mock search result for '{query}': The capital of France is Paris."
    except requests.RequestException as e:
        return f"Error: Web search failed. {e}"

def pdf_parser(file_path: str) -> str:
    """
    Parses a PDF file and returns its text content.
    This tool uses the pypdf library to extract text from a local PDF file.
    """
    print(f"INFO: Parsing PDF at '{file_path}'...")
    try:
        reader = PdfReader(file_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
        return f"Successfully parsed PDF. Content: {text[:1000]}..."
    except FileNotFoundError:
        return f"Error: File not found at '{file_path}'."
    except Exception as e:
        return f"Error: Failed to parse PDF. {e}"

def python_repl(code: str) -> str:
    """
    Executes a snippet of Python code in a restricted environment and captures the output.

    !!! WARNING !!!
    This uses `exec` and is not safe for production environments. It is intended
    for use in a controlled, local prototype setting.

    Args:
        code (str): The Python code to execute.

    Returns:
        str: The captured stdout from the executed code.
    """
    print(f"INFO: Executing Python code:\n---\n{code}\n---")
    old_stdout = sys.stdout
    redirected_output = io.StringIO()
    try:
        with redirect_stdout(redirected_output):
            exec(code, {})
        output = redirected_output.getvalue()
        return f"Execution successful. Output:\n{output}"
    except Exception as e:
        return f"Error: Code execution failed. {e}"
    finally:
        sys.stdout = old_stdout

# --- Tool Registry ---
# A simple dictionary to map tool names to their functions.
# The Executor will use this registry to call the correct tool.
TOOL_REGISTRY = {
    "web_search": web_search,
    "pdf_parser": pdf_parser,
    "python_repl": python_repl,
}

def get_tool(name: str):
    """
    Retrieves a tool function from the registry.
    """
    tool = TOOL_REGISTRY.get(name)
    if not tool:
        raise ValueError(f"Tool '{name}' not found in the registry.")
    return tool

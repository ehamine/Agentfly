# tests/test_tools.py
import unittest
from unittest.mock import patch, MagicMock
import requests
from tools import web_search, python_repl, get_tool, pdf_parser

class TestTools(unittest.TestCase):

    @patch('tools.requests.get')
    def test_web_search_success(self, mock_get):
        """Test web_search with a mocked successful response."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = "<html><body><p>Python's asyncio is great.</p></body></html>"
        mock_get.return_value = mock_response

        result = web_search("python async")
        self.assertIn("Python's asyncio is great.", result)
        self.assertIn("Successfully fetched content", result)

    @patch('tools.requests.get')
    def test_web_search_failure(self, mock_get):
        """Test web_search with a mocked failed response."""
        mock_get.side_effect = requests.RequestException("Connection timed out")

        result = web_search("python async")
        self.assertIn("Error: Web search failed", result)

    @patch('tools.PdfReader')
    def test_pdf_parser_success(self, mock_pdf_reader):
        """Test pdf_parser with a mocked PDF file."""
        mock_page = MagicMock()
        mock_page.extract_text.return_value = "This is text from a PDF."

        mock_reader_instance = MagicMock()
        mock_reader_instance.pages = [mock_page]
        mock_pdf_reader.return_value = mock_reader_instance

        result = pdf_parser("dummy/path/to.pdf")
        self.assertIn("Successfully parsed PDF", result)
        self.assertIn("This is text from a PDF.", result)

    def test_python_repl(self):
        """Test the python_repl for correct execution and output capturing."""
        code = "x = 10\ny = 20\nprint(f'The sum is {x + y}')"
        result = python_repl(code)
        self.assertIn("Execution successful", result)
        self.assertIn("The sum is 30", result)

    def test_python_repl_error(self):
        """Test the python_repl handles execution errors."""
        code = "print(1/0)"
        result = python_repl(code)
        self.assertIn("Error: Code execution failed", result)
        self.assertIn("division by zero", result)

    def test_get_tool(self):
        """Test the tool registry function."""
        self.assertEqual(get_tool("web_search"), web_search)
        self.assertEqual(get_tool("python_repl"), python_repl)

        with self.assertRaises(ValueError):
            get_tool("non_existent_tool")

if __name__ == '__main__':
    unittest.main()

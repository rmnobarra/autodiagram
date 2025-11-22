import unittest
from unittest.mock import patch, MagicMock, mock_open
from src.agents.tester import tester_agent
from src.state import GraphState

class TestTesterAgent(unittest.TestCase):

    @patch('os.makedirs')
    @patch('builtins.open', new_callable=mock_open)
    @patch('subprocess.run')
    def test_tester_agent_success(self, mock_subprocess_run, mock_open_file, mock_makedirs):
        # Arrange
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_subprocess_run.return_value = mock_result

        initial_state: GraphState = {
            "user_request": "",
            "entities_json": {},
            "diagram_code": "print('success')",
            "error_log": "some error", # to check it's cleared
            "iteration_count": 0,
            "image_path": "",
        }

        # Act
        result_state = tester_agent(initial_state)

        # Assert
        mock_makedirs.assert_called_once_with("output", exist_ok=True)
        mock_open_file.assert_called_once_with("output/temp_diagram.py", "w")
        mock_subprocess_run.assert_called_once()
        self.assertIsNone(result_state["error_log"])
        self.assertEqual(result_state["image_path"], "output/arquitetura.png")

    @patch('os.makedirs')
    @patch('builtins.open', new_callable=mock_open)
    @patch('subprocess.run')
    def test_tester_agent_failure(self, mock_subprocess_run, mock_open_file, mock_makedirs):
        # Arrange
        mock_result = MagicMock()
        mock_result.returncode = 1
        mock_result.stderr = "some error"
        mock_subprocess_run.return_value = mock_result

        initial_state: GraphState = {
            "user_request": "",
            "entities_json": {},
            "diagram_code": "print('failure')",
            "error_log": None,
            "iteration_count": 0,
            "image_path": "",
        }

        # Act
        result_state = tester_agent(initial_state)

        # Assert
        mock_makedirs.assert_called_once_with("output", exist_ok=True)
        mock_open_file.assert_called_once_with("output/temp_diagram.py", "w")
        mock_subprocess_run.assert_called_once()
        self.assertEqual(result_state["error_log"], "some error")
        self.assertEqual(result_state["iteration_count"], 1)

if __name__ == '__main__':
    unittest.main()

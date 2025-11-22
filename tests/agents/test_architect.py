import unittest
from unittest.mock import patch, MagicMock
from src.agents.architect import architect_agent
from src.state import GraphState

class TestArchitectAgent(unittest.TestCase):

    @patch('src.agents.architect.JsonOutputParser')
    @patch('src.agents.architect.ChatGoogleGenerativeAI')
    @patch('src.agents.architect.ChatPromptTemplate')
    def test_architect_agent(self, mock_chat_prompt_template, mock_chat_google_genai, mock_json_parser):
        # Arrange
        mock_prompt = MagicMock()
        mock_model = MagicMock()
        mock_parser = MagicMock()

        mock_chat_prompt_template.from_template.return_value = mock_prompt
        mock_chat_google_genai.return_value = mock_model
        mock_json_parser.return_value = mock_parser

        mock_chain_part1 = MagicMock()
        mock_prompt.__or__.return_value = mock_chain_part1
        mock_chain_part1.__or__.return_value = MagicMock()
        
        final_chain = mock_chain_part1.__or__.return_value
        
        enriched_json = {
            "nodes": [{"id": "a", "label": "A", "type": "Server", "class_name": "EC2", "import_path": "diagrams.aws.compute.EC2"}],
            "edges": [],
            "clusters": {}
        }
        final_chain.invoke.return_value = enriched_json

        initial_state: GraphState = {
            "user_request": "a server",
            "entities_json": {
                "nodes": [{"id": "a", "label": "A", "type": "Server"}],
                "edges": [],
                "clusters": {}
            },
            "diagram_code": "",
            "error_log": None,
            "iteration_count": 0,
            "image_path": "",
        }

        # Act
        result_state = architect_agent(initial_state)

        # Assert
        final_chain.invoke.assert_called_once()
        self.assertEqual(result_state["entities_json"], enriched_json)

if __name__ == '__main__':
    unittest.main()

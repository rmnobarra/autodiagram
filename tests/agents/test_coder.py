import unittest
from unittest.mock import patch, MagicMock
from src.agents.coder import coder_agent
from src.state import GraphState

class TestCoderAgent(unittest.TestCase):

    @patch('src.agents.coder.StrOutputParser')
    @patch('src.agents.coder.ChatGoogleGenerativeAI')
    @patch('src.agents.coder.ChatPromptTemplate')
    def test_coder_agent(self, mock_chat_prompt_template, mock_chat_google_genai, mock_str_parser):
        # Arrange
        mock_prompt = MagicMock()
        mock_model = MagicMock()
        mock_parser = MagicMock()

        mock_chat_prompt_template.from_template.return_value = mock_prompt
        mock_chat_google_genai.return_value = mock_model
        mock_str_parser.return_value = mock_parser

        mock_chain_part1 = MagicMock()
        mock_prompt.__or__.return_value = mock_chain_part1
        mock_chain_part1.__or__.return_value = MagicMock()
        
        final_chain = mock_chain_part1.__or__.return_value
        
        diagram_code = "from diagrams import Diagram"
        final_chain.invoke.return_value = diagram_code

        initial_state: GraphState = {
            "user_request": "a server",
            "entities_json": {
                "nodes": [{"id": "a", "label": "A", "type": "Server", "class_name": "EC2", "import_path": "diagrams.aws.compute.EC2"}],
                "edges": [],
                "clusters": {}
            },
            "diagram_code": "",
            "error_log": None,
            "iteration_count": 0,
            "image_path": "",
        }

        # Act
        result_state = coder_agent(initial_state)

        # Assert
        final_chain.invoke.assert_called_once()
        self.assertEqual(result_state["diagram_code"], diagram_code)

if __name__ == '__main__':
    unittest.main()

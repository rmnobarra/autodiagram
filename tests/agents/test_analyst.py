import unittest
from unittest.mock import patch, MagicMock
from src.agents.analyst import analyst_agent
from src.state import GraphState

class TestAnalystAgent(unittest.TestCase):

    @patch('src.agents.analyst.JsonOutputParser')
    @patch('src.agents.analyst.ChatGoogleGenerativeAI')
    @patch('src.agents.analyst.ChatPromptTemplate')
    def test_analyst_agent(self, mock_chat_prompt_template, mock_chat_google_genai, mock_json_parser):
        # Arrange
        # Mock the components of the chain
        mock_prompt = MagicMock()
        mock_model = MagicMock()
        mock_parser = MagicMock()

        # `from_template` returns a prompt template instance
        mock_chat_prompt_template.from_template.return_value = mock_prompt

        # The constructor of ChatGoogleGenerativeAI returns a model instance
        mock_chat_google_genai.return_value = mock_model
        
        # The constructor of JsonOutputParser returns a parser instance
        mock_json_parser.return_value = mock_parser

        # Mock the chaining (`|`) operation
        # `prompt | model` returns a new runnable, which when `|` with `parser` returns the final chain
        mock_chain_part1 = MagicMock()
        mock_prompt.__or__.return_value = mock_chain_part1
        mock_chain_part1.__or__.return_value = MagicMock()
        
        # The final chain's invoke method will be called
        final_chain = mock_chain_part1.__or__.return_value
        
        expected_json = {
            "nodes": [{"id": "a", "label": "A", "type": "Server"}],
            "edges": [],
            "clusters": {}
        }
        final_chain.invoke.return_value = expected_json

        initial_state: GraphState = {
            "user_request": "a server",
            "entities_json": {},
            "diagram_code": "",
            "error_log": None,
            "iteration_count": 0,
            "image_path": "",
        }

        # Act
        result_state = analyst_agent(initial_state)

        # Assert
        # Check that the chain was invoked with the correct input
        final_chain.invoke.assert_called_once_with({"user_request": "a server"})
        
        # Check that the state is updated correctly
        self.assertEqual(result_state["entities_json"], expected_json)
        self.assertEqual(result_state["user_request"], "a server")

if __name__ == '__main__':
    unittest.main()
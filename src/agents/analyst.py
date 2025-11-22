import json
import re
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

from src.state import GraphState

def slugify(text: str) -> str:
    """
    Converts a string to a slug.
    """
    text = text.lower()
    text = re.sub(r'[\s\W]+', '-', text)
    return text.strip('-')


def analyst_agent(state: GraphState) -> GraphState:
    """
    Analyzes the user request and extracts entities into a list of tool calls.

    Args:
        state: The current graph state.

    Returns:
        The updated graph state with the tool_calls.
    """
    print("---ANALYZING USER REQUEST---")
    
    with open("src/prompts/analyst.txt", "r") as f:
        prompt_template = f.read()

    prompt = ChatPromptTemplate.from_template(template=prompt_template)
    
    model = ChatGoogleGenerativeAI(model="gemini-2.5-pro", temperature=0)
    
    parser = JsonOutputParser()

    chain = prompt | model | parser

    tool_calls_json = chain.invoke({"user_request": state["user_request"]})
    
    diagram_filename = slugify(state["user_request"])
    diagram_title = state["user_request"]

    return {
        **state,
        "tool_calls": tool_calls_json.get("tool_calls", []),
        "diagram_filename": diagram_filename,
        "diagram_title": diagram_title,
    }


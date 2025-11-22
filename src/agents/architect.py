import json
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

from src.state import GraphState

def architect_agent(state: GraphState) -> GraphState:
    """
    Enriches the generic JSON with AWS-specific information.

    Args:
        state: The current graph state.

    Returns:
        The updated graph state with the enriched entities_json.
    """
    print("---ENRICHING WITH AWS INFO---")
    
    with open("src/prompts/architect.txt", "r") as f:
        prompt_template = f.read()

    prompt = ChatPromptTemplate.from_template(template=prompt_template)
    
    model = ChatGoogleGenerativeAI(model="gemini-2.5-pro", temperature=0)
    
    parser = JsonOutputParser()

    chain = prompt | model | parser

    entities_json_str = json.dumps(state["entities_json"])
    
    enriched_json = chain.invoke({"generic_json": entities_json_str})
    
    return {
        **state,
        "entities_json": enriched_json,
    }

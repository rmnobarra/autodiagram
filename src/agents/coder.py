import json
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from src.state import GraphState

def coder_agent(state: GraphState) -> GraphState:
    """
    Generates the Python code for the diagram.

    Args:
        state: The current graph state.

    Returns:
        The updated graph state with the diagram_code.
    """
    print("---GENERATING DIAGRAM CODE---")

    with open("src/prompts/coder.txt", "r") as f:
        prompt_template = f.read()

    prompt = ChatPromptTemplate.from_template(template=prompt_template)
    
    model = ChatGoogleGenerativeAI(model="gemini-2.5-pro", temperature=0)
    
    parser = StrOutputParser()

    chain = prompt | model | parser

    entities_json_str = json.dumps(state["entities_json"])
    
    if state.get("error_log"):
        print("---RETRYING WITH ERROR LOG---")
        user_input = f"""
        O código anterior falhou com este erro:
        {state['error_log']}

        Corrija o código.

        JSON para referência:
        {entities_json_str}
        """
    else:
        user_input = entities_json_str
        
    diagram_code = chain.invoke({
        "json_input": user_input,
        "error_log": state.get("error_log") or "",
        "filename": state["diagram_filename"],
        "diagram_title": state["diagram_title"],
    })
    
    return {
        **state,
        "diagram_code": diagram_code,
    }

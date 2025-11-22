import sys
from dotenv import load_dotenv
from langgraph.graph import StateGraph, END

from src.state import GraphState
from src.agents.analyst import analyst_agent
from src.agents.json_builder import json_builder_agent
from src.agents.architect import architect_agent
from src.agents.coder import coder_agent
from src.agents.tester import tester_agent

def should_continue(state: GraphState) -> str:
    """
    Determines whether to continue the workflow.
    """
    if state.get("error_log") is None:
        return "end"
    elif state["iteration_count"] >= 3:
        return "end"
    else:
        return "retry"

def main():
    """
    The main function of the application.
    """
    load_dotenv()

    workflow = StateGraph(GraphState)

    # Add nodes
    workflow.add_node("analyst", analyst_agent)
    workflow.add_node("json_builder", json_builder_agent)
    workflow.add_node("architect", architect_agent)
    workflow.add_node("coder", coder_agent)
    workflow.add_node("tester", tester_agent)

    # Add edges
    workflow.set_entry_point("analyst")
    workflow.add_edge("analyst", "json_builder")
    workflow.add_edge("json_builder", "architect")
    workflow.add_edge("architect", "coder")
    workflow.add_edge("coder", "tester")

    # Add conditional edges
    workflow.add_conditional_edges(
        "tester",
        should_continue,
        {
            "end": END,
            "retry": "coder",
        },
    )

    app = workflow.compile()

    if len(sys.argv) > 1:
        user_request = " ".join(sys.argv[1:])
    else:
        user_request = "Um usuário se conecta a um load balancer que direciona para duas instâncias EC2 em uma VPC. As instâncias EC2 se conectam a um banco de dados RDS."

    initial_state: GraphState = {
        "user_request": user_request,
        "entities_json": {},
        "diagram_code": "",
        "error_log": None,
        "iteration_count": 0,
        "image_path": "",
        "diagram_filename": None,
        "diagram_title": None,
    }
    
    final_state = app.invoke(initial_state)

    if final_state["error_log"] is None:
        print(f"✅ Diagrama gerado em: {final_state['image_path']}")
    else:
        print(f"❌ Falha após 3 tentativas. Erro final: {final_state['error_log']}")

if __name__ == "__main__":
    main()

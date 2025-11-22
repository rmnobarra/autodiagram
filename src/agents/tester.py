import os
import sys
import subprocess
from src.state import GraphState

def tester_agent(state: GraphState) -> GraphState:
    """
    Tests the generated diagram code.

    Args:
        state: The current graph state.

    Returns:
        The updated graph state with the test results.
    """
    print("---TESTING DIAGRAM CODE---")
    
    # Create output directory if it doesn't exist
    os.makedirs("output", exist_ok=True)
    
    # Save the code to a temporary file
    temp_file_path = "output/temp_diagram.py"
    with open(temp_file_path, "w") as f:
        f.write(state["diagram_code"])
        
    # Execute the code
    try:
        result = subprocess.run(
            [sys.executable, temp_file_path],
            capture_output=True,
            text=True,
            check=False,
        )
        
        if result.returncode == 0:
            print("---CODE EXECUTED SUCCESSFULLY---")
            image_path = f"output/{state['diagram_filename']}.png"
            return {
                **state,
                "error_log": None,
                "image_path": image_path,
            }
        else:
            print("---CODE EXECUTION FAILED---")
            error_log = result.stderr
            if "Graphviz" in error_log:
                error_log += "\n\nCRITICAL: Graphviz not found. Please install it on your system."
            
            return {
                **state,
                "error_log": error_log,
                "iteration_count": state["iteration_count"] + 1,
            }
    except FileNotFoundError:
        print("---CRITICAL ERROR: INTERPRETER NOT FOUND---")
        return {
            **state,
            "error_log": f"Critical Error: Python interpreter not found at {sys.executable}",
            "iteration_count": state["iteration_count"] + 1,
        }

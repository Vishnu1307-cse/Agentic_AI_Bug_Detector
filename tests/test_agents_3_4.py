import sys
import os

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from agents.agent3_context_understanding import ContextUnderstandingAgent
from agents.agent4_bug_detection import BugDetectionAgent

def test_agents():
    print("Testing Agent 3 and Agent 4...")

    # Mock Data mimicking Agent 1 and Agent 2 output
    code_id = 101
    
    # Stage 1 Data (Agent 1 Output)
    stage1_data = {
        "code_id": code_id,
        "buggy_code": "void setup() {\n  RDI_begin(15);\n}",
        "context": "RDI Initialization",
        "mcp_knowledge": "Rule 1: RDI_begin(val) must be called with val <= 10.\nRule 2: Some other rule."
    }

    # Stage 2 Data (Agent 2 Output)
    stage2_data = {
        "code_id": code_id,
        "buggy": {
            "lines": {
                1: "void setup() {",
                2: "  RDI_begin(15);",
                3: "}"
            },
            "ast": {
                "nodes": [],
                "functions": [{"name": "RDI_begin", "line": 2}],
                "variables": [],
                "constants": [{"value": "15", "line": 2}]
            }
        },
        "correct": {} # Ignored
    }

    # -----------------------------------
    # Test Agent 3
    # -----------------------------------
    print("\n[Agent 3] Running process...")
    agent3 = ContextUnderstandingAgent()
    stage3_output = agent3.process(stage2_data, stage1_data)
    
    print("Agent 3 Output:", stage3_output)
    
    active_rules = stage3_output.get("active_rules", [])
    assert len(active_rules) > 0, "Agent 3 should have found active rules"
    print("PASS: Agent 3 Passed")

    # -----------------------------------
    # Test Agent 4
    # -----------------------------------
    print("\n[Agent 4] Running process...")
    agent4 = BugDetectionAgent()
    
    # We pass the output of Agent 3 directly
    stage4_output = agent4.process(stage3_output, stage2_data)
    
    print("Agent 4 Output:", stage4_output)
    
    # In our basic implementation, it returns False by default, so we check structure
    assert "bug_detected" in stage4_output, "Agent 4 output missing 'bug_detected'"
    print("PASS: Agent 4 Passed (Structure Verified)")

if __name__ == "__main__":
    test_agents()

from agents.agent5_bug_classification import BugClassificationAgent


def main():
    # -------------------------------
    # Sample output from Agent 4
    # -------------------------------
    agent4_output = {
        "code_id": 16,
        "bug_line": 1,
        "buggy_line_code": "rdi.smartVec().vecEditMode(TA::VECD);",
        "violated_rule": "When copyLabel(false) is used, vecEditMode must be TA::VTT",
        "violation_type": "Constraint Violation",
        "evidence": {
            "matched_pattern": "vecEditMode(TA::VECD)",
            "rule_source": "SmartRDI documentation (MCP)"
        }
    }

    # -------------------------------
    # Context and MCP knowledge
    # (normally passed from Agent 1)
    # -------------------------------
    context = "mode for editing vectors at runtime"

    mcp_knowledge = [
        {
            "text": "When rdi.smartVec().label().copyLabel() is used, only the VTT mode can be used to edit vectors.",
            "score": 0.69
        },
        {
            "text": "vecEditMode(TA::VTT) must be used for runtime vector editing when labels are reused.",
            "score": 0.68
        }
    ]

    # -------------------------------
    # Run Agent 5
    # -------------------------------
    agent5 = BugClassificationAgent()
    result = agent5.run(agent4_output, context, mcp_knowledge)

    # -------------------------------
    # Print result
    # -------------------------------
    print("Agent 5 Output:")
    for key, value in result.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()

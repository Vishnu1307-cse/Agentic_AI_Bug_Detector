# tests/test_agent2.py

from agents.agent2_code_parsing import CodeParsingAgent


def test_agent2_basic():

    agent = CodeParsingAgent()

    payload = {
        "code_id": 1,
        "buggy_code": "void main() {\nRDI_begin();\n}",
        "correct_code": "void main() {\nRDI_END();\n}",
    }

    result = agent.process(payload)

    print("RESULT:", result)

    assert "buggy" in result
    assert "lines" in result["buggy"]
    assert result["buggy"]["lines"][2] == "RDI_begin();"

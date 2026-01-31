import asyncio
from agents.agent6_explanation_generator import ExplanationGenerationAgent

async def main():
    agent6 = ExplanationGenerationAgent(llm_client=None)  # rule-based only

    input_data = {
        "code_id": 16,
        "bug_line": 1,
        "buggy_line_code": "rdi.smartVec().vecEditMode(TA::VECD);",
        "bug_type": "Incorrect API Mode Selection",
        "context": "mode for editing vectors at runtime",
        "mcp_knowledge": [
            {
                "text": "When rdi.smartVec().label().copyLabel() is used, only the VTT mode can be used to edit vectors.",
                "score": 0.69
            }
        ]
    }

    result = await agent6.run(input_data)
    print(result)

if __name__ == "__main__":
    asyncio.run(main())

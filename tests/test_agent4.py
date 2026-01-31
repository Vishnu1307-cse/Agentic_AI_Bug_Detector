import asyncio
from agents.agent4_bug_detection import BugDetectionAgent


async def main():
    # -------------------------------
    # Sample input (mocked Agent 3 output)
    # -------------------------------
    agent3_output = {
        "code_id": 42,
        "buggy": {
            "lines": {
                1: 'rdi.smartVec().vecEditMode(TA::VECD);',
                2: 'RDI_BEGIN();',
                3: 'rdi.smartVec().label("sLabel").copyLabel(false).pin(A)',
                4: '    .writeData("rt", 8, 0)',
                5: '    .execute();',
                6: 'RDI_END();'
            }
        },
        "mcp_knowledge": [
            {
                "text": (
                    "When rdi.smartVec().label().copyLabel() is used, "
                    "only the VTT mode can be used to edit vectors."
                ),
                "score": 0.69
            }
        ]
    }

    # -------------------------------
    # Run Agent 4 (LLM disabled)
    # -------------------------------
    agent4 = BugDetectionAgent(llm_client=None)
    result = await agent4.run(agent3_output)

    # -------------------------------
    # Print output
    # -------------------------------
    print("Agent 4 Output:")
    for key, value in result.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    asyncio.run(main())

import asyncio
from agents.agent5_bug_classification import BugClassificationAgent
from utils.hf_llm_client import HuggingFaceLLMClient


async def main():
    agent4_output = {
        "code_id": 42,
        "bug_detected": True,
        "bug_details": {
            "line_number": 15,
            "violation_type": "function_signature_mismatch",
            "technical_detail": (
                "Function 'RDI_begin' called with 1 argument; "
                "Manual specifies 0 arguments (void)."
            ),
            "raw_code_snippet": "RDI_begin(10);"
        }
    }

    llm_client = HuggingFaceLLMClient()
    agent5 = BugClassificationAgent(llm_client=llm_client)

    result = await agent5.run(agent4_output)

    print("Agent 5 Output:")
    for k, v in result.items():
        print(f"{k}: {v}")


if __name__ == "__main__":
    asyncio.run(main())

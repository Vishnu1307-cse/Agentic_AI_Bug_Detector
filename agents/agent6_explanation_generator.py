class ExplanationGenerationAgent:
    def __init__(self, llm_client=None):
        self.llm_client = llm_client

    async def run(self, input_data: dict) -> dict:
        base_explanation = self._rule_based_explanation(input_data)

        final_explanation = base_explanation
        if self.llm_client:
            try:
                final_explanation = await self._rewrite_explanation(
                    base_explanation
                )
            except Exception:
                final_explanation = base_explanation

        return {
            "code_id": input_data["code_id"],
            "bug_line": input_data["bug_line"],
            "explanation": final_explanation
        }

    async def _rewrite_explanation(self, explanation: str) -> str:
        prompt = (
            "Rewrite the explanation clearly and concisely.\n"
            "Do not add new information.\n\n"
            f"Explanation:\n{explanation}"
        )
        return await self.llm_client(prompt)

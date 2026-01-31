class ExplanationGenerationAgent:
    """
    Agent 6: Generates a human-readable explanation for a detected bug.
    Optionally enhances the explanation using an LLM.
    """

    def __init__(self, llm_client=None):
        """
        llm_client: async callable(prompt: str) -> str
        """
        self.llm_client = llm_client

    async def run(self, input_data: dict) -> dict:
        # 1️⃣ Always generate a deterministic explanation first
        base_explanation = self._rule_based_explanation(input_data)

        # 2️⃣ Optionally enhance using LLM
        final_explanation = base_explanation
        if self.llm_client:
            try:
                final_explanation = await self._rewrite_explanation(
                    base_explanation
                )
            except Exception:
                # Safe fallback
                final_explanation = base_explanation

        return {
            "code_id": input_data["code_id"],
            "bug_line": input_data["bug_line"],
            "explanation": final_explanation
        }

    def _rule_based_explanation(self, data: dict) -> str:
        """
        Deterministic explanation generator (ground truth anchor)
        """

        buggy_line = data["buggy_line_code"].strip()
        bug_type = data["bug_type"]
        context = data["context"]

        explanation = (
            f"The issue is caused by an {bug_type}. "
            f"The line `{buggy_line}` does not follow the expected behavior for {context}. "
        )

        # Use top MCP evidence if available
        mcp_knowledge = data.get("mcp_knowledge", [])
        if mcp_knowledge:
            top_doc = sorted(
                mcp_knowledge,
                key=lambda x: x.get("score", 0),
                reverse=True
            )[0]
            doc_text = top_doc.get("text", "").split("\n")[0].strip()
            if doc_text:
                explanation += f"According to the documentation, {doc_text}. "

        explanation += "Correcting this usage will resolve the issue."

        return explanation

    async def _rewrite_explanation(self, explanation: str) -> str:
        """
        Rewrite-only LLM enhancement (minimal tokens)
        """
        prompt = (
            "Rewrite the explanation clearly and concisely.\n"
            "Do not add new information.\n\n"
            f"Explanation:\n{explanation}"
        )
        return await self.llm_client(prompt)

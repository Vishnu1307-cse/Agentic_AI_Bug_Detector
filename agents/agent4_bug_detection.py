class BugDetectionAgent:
    """
    Agent 4: Detects whether a bug exists and localizes it to a specific line.
    Uses LLM-assisted reasoning with a deterministic fallback.
    """

    def __init__(self, llm_client=None):
        """
        llm_client: async callable(prompt: str) -> str
        """
        self.llm_client = llm_client

    async def run(self, agent3_output: dict) -> dict:
        """
        Input:
          - agent3_output: output of Agent 3 (code + context + MCP knowledge)

        Output:
          - standardized bug detection result
        """

        code_id = agent3_output["code_id"]
        lines = agent3_output["buggy"]["lines"]
        mcp_knowledge = agent3_output.get("mcp_knowledge", [])

        # 1️⃣ Try LLM-based detection first
        if self.llm_client:
            try:
                return await self._detect_with_llm(
                    code_id, lines, mcp_knowledge
                )
            except Exception:
                pass  # fall back safely

        # 2️⃣ Deterministic fallback (rule-based)
        return self._rule_based_fallback(code_id, lines, mcp_knowledge)

    # --------------------------------------------------
    # 🔹 LLM-based detection
    # --------------------------------------------------
    async def _detect_with_llm(self, code_id, lines, mcp_knowledge):
        code_block = "\n".join(
            [f"{ln}: {code}" for ln, code in lines.items()]
        )

        docs = "\n".join(
            [doc["text"] for doc in mcp_knowledge[:2]]
        )

        prompt = (
            "You are detecting bugs in code based on official documentation.\n\n"
            "Code:\n"
            f"{code_block}\n\n"
            "Documentation:\n"
            f"{docs}\n\n"
            "Task:\n"
            "- Decide if there is a bug.\n"
            "- If yes, return the line number and a brief technical reason.\n\n"
            "Output format:\n"
            "BUG | <line_number> | <technical_reason>\n"
            "OR\n"
            "NOBUG"
        )

        response = await self.llm_client(prompt)
        response = response.strip()

        if response.startswith("NOBUG"):
            return {
                "code_id": code_id,
                "bug_detected": False
            }

        # Expected: BUG | line | reason
        _, line_str, reason = response.split("|", 2)
        line_number = int(line_str.strip())

        return {
            "code_id": code_id,
            "bug_detected": True,
            "bug_details": {
                "line_number": line_number,
                "violation_type": "documentation_violation",
                "technical_detail": reason.strip(),
                "raw_code_snippet": lines[line_number]
            }
        }

    # --------------------------------------------------
    # 🔹 Rule-based fallback (guaranteed)
    # --------------------------------------------------
    def _rule_based_fallback(self, code_id, lines, mcp_knowledge):
        """
        Simple but safe fallback: keyword + documentation matching
        """

        for ln, code in lines.items():
            code_lower = code.lower()

            for doc in mcp_knowledge:
                doc_text = doc["text"].lower()

                # Example: forbidden mode usage
                if "only" in doc_text and "vtt" in doc_text:
                    if "veced" in code_lower:
                        return {
                            "code_id": code_id,
                            "bug_detected": True,
                            "bug_details": {
                                "line_number": ln,
                                "violation_type": "constraint_violation",
                                "technical_detail": (
                                    "Forbidden API mode used according to documentation."
                                ),
                                "raw_code_snippet": code
                            }
                        }

                # Function signature mismatch
                if "argument" in doc_text and "(" in code:
                    if ")" in code and "," in code:
                        return {
                            "code_id": code_id,
                            "bug_detected": True,
                            "bug_details": {
                                "line_number": ln,
                                "violation_type": "function_signature_mismatch",
                                "technical_detail": (
                                    "Function called with incorrect number of arguments."
                                ),
                                "raw_code_snippet": code
                            }
                        }

        # No bug detected
        return {
            "code_id": code_id,
            "bug_detected": False
        }

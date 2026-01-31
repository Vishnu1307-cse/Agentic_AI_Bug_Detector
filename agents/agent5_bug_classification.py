class BugClassificationAgent:
    """
    Agent 5: Classifies bugs using an LLM when available,
    otherwise falls back to rule-based classification.
    """

    def __init__(self, llm_client=None):
        self.llm_client = llm_client
        self.allowed_bug_types = [
            "Incorrect API Mode Selection",
            "Function Signature Mismatch",
            "Invalid Parameter Value",
            "Unsupported API Usage",
            "Missing Required API Call",
            "Logical Error",
            "Unknown Bug Type"
        ]

    async def run(self, agent4_output: dict) -> dict:
        details = agent4_output["bug_details"]

        bug_type = "Unknown Bug Type"
        confidence = 0.5

        # 🔹 Try LLM first
        if self.llm_client:
            try:
                bug_type, confidence = await self._classify_with_llm(
                    details["technical_detail"]
                )
            except Exception as e:
                # 🔒 HARD FALLBACK (network / HF issues)
                bug_type, confidence = self._rule_based_fallback(
                    details["technical_detail"]
                )

        else:
            bug_type, confidence = self._rule_based_fallback(
                details["technical_detail"]
            )

        return {
            "code_id": agent4_output["code_id"],
            "bug_line": details["line_number"],
            "buggy_line_code": details["raw_code_snippet"],
            "bug_type": bug_type,
            "bug_category": self._map_category(bug_type),
            "confidence": confidence
        }

    def _rule_based_fallback(self, technical_detail: str):
        text = technical_detail.lower()

        if "argument" in text and "specifies" in text:
            return "Function Signature Mismatch", 0.9

        if "not supported" in text:
            return "Unsupported API Usage", 0.85

        if "must" in text or "only" in text:
            return "Constraint Violation", 0.8

        return "Unknown Bug Type", 0.5

    async def _classify_with_llm(self, technical_detail: str):
        prompt = (
            "Choose the best bug type from the list below.\n"
            "Return ONLY the bug type and a confidence score.\n\n"
            f"Bug Types:\n{', '.join(self.allowed_bug_types)}\n\n"
            f"Bug Description:\n{technical_detail}\n\n"
            "Format:\nBugType | Confidence"
        )

        response = await self.llm_client(prompt)

        bug_type, confidence = response.split("|")
        bug_type = bug_type.strip()
        confidence = float(confidence.strip())

        if bug_type not in self.allowed_bug_types:
            return "Unknown Bug Type", 0.5

        return bug_type, confidence

    def _map_category(self, bug_type: str) -> str:
        if bug_type in {
            "Incorrect API Mode Selection",
            "Function Signature Mismatch",
            "Unsupported API Usage",
            "Missing Required API Call"
        }:
            return "API Misuse"
        if bug_type == "Invalid Parameter Value":
            return "Value Error"
        if bug_type == "Logical Error":
            return "Logic Error"
        return "Unclassified"

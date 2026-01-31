class BugClassificationAgent:
    """
    Agent 5: Classifies the detected bug into a bug type and category
    using the violated rule and evidence from Agent 4.
    """

    def run(self, agent4_output: dict, context: str, mcp_knowledge: list) -> dict:
        """
        Parameters:
        - agent4_output: output dictionary from Agent 4
        - context: original context string (from Agent 1)
        - mcp_knowledge: documentation snippets (from Agent 1)

        Returns:
        - classification result dictionary
        """

        bug_type, bug_category = self._classify(
            violated_rule=agent4_output["violated_rule"],
            violation_type=agent4_output["violation_type"],
            matched_pattern=agent4_output["evidence"]["matched_pattern"]
        )

        return {
            "code_id": agent4_output["code_id"],
            "bug_line": agent4_output["bug_line"],
            "buggy_line_code": agent4_output["buggy_line_code"],
            "bug_type": bug_type,
            "bug_category": bug_category,
            "context": context,
            "mcp_knowledge": mcp_knowledge
        }

    def _classify(self, violated_rule: str, violation_type: str, matched_pattern: str):
        """
        Rule-based bug classification logic
        """

        rule_lower = violated_rule.lower()
        pattern_lower = matched_pattern.lower()

        # 🔹 API misuse / incorrect parameter usage
        if "veced" in pattern_lower or "api" in rule_lower:
            return (
                "Incorrect API Mode Selection",
                "API Misuse"
            )

        # 🔹 Constraint violation
        if "must" in rule_lower or "only" in rule_lower:
            return (
                "Constraint Violation",
                "Specification Violation"
            )

        # 🔹 Fallback
        return (
            "Unknown Bug Type",
            "Unclassified"
        )

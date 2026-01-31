from typing import Optional, Dict, Any
from pydantic import BaseModel
import re


class DetectedBug(BaseModel):
    line_number: int
    violation_type: str
    technical_detail: str
    raw_code_snippet: str


class Agent4Output(BaseModel):
    code_id: int
    bug_detected: bool
    bug_details: Optional[DetectedBug]


class BugDetectionAgent:
    """
    Agent 4: Validates code against rules to find the bug line.
    """

    def process(self, stage3_data: dict, stage2_data: dict) -> Dict[str, Any]:

        active_rules = stage3_data.get("active_rules", [])
        code_id = stage3_data.get("code_id")
        buggy_code_lines = stage2_data.get("buggy", {}).get("lines", {})

        # No rules or no buggy lines
        if not active_rules or not buggy_code_lines:
            return Agent4Output(
                code_id=code_id,
                bug_detected=False,
                bug_details=None,
            ).model_dump()

        for rule in active_rules:

            if isinstance(rule, dict):
                element_name = rule.get("element_name", "")
                related_rules = rule.get("related_rules", "")
            else:
                element_name = rule.element_name
                related_rules = rule.related_rules

            for line_num, line_content in buggy_code_lines.items():

                if element_name not in line_content:
                    continue

                # Extract numeric constraints from rules and code
                rule_nums = [
                    float(s)
                    for s in re.findall(r"-?\d+\.?\d*", related_rules)
                ]

                code_nums = [
                    float(s)
                    for s in re.findall(r"-?\d+\.?\d*", line_content)
                ]

                violated = False
                detail = ""

                # Range-based heuristic
                if rule_nums and code_nums:
                    max_allowed = min(rule_nums)
                    for val in code_nums:
                        if val > max_allowed:
                            violated = True
                            detail = (
                                f"Value {val} exceeds allowed maximum "
                                f"{max_allowed} specified in rule."
                            )

                # Keyword-based constraint heuristic
                rule_lower = related_rules.lower()
                if "must" in rule_lower or "only" in rule_lower:
                    violated = True
                    if not detail:
                        detail = (
                            f"Line violates constraint described in rule: "
                            f"{related_rules}"
                        )

                if violated:

                    bug = DetectedBug(
                        line_number=line_num,
                        violation_type="Rule Violation",
                        technical_detail=detail,
                        raw_code_snippet=line_content,
                    )

                    return {
                        "code_id": code_id,
                        "bug_detected": True,
                        "violated_rule": related_rules,
                        "violation_type": bug.violation_type,
                        "evidence": {
                            "matched_pattern": element_name,
                            "rule_text": related_rules,
                        },
                        "bug_line": line_num,
                        "buggy_line_code": line_content,
                        "bug_details": bug.model_dump(),
                    }

        # Nothing violated
        return Agent4Output(
            code_id=code_id,
            bug_detected=False,
            bug_details=None,
        ).model_dump()

from typing import Dict, List, Any
import re
import csv
import os

from utils.logger import get_logger

logger = get_logger("Agent8AutoFix")


class AutoFixAgent:
    """
    Agent 8: Domain-Aware Auto-Fix Agent

    Repairs Infineon / RDI DSL style bugs:
    - Incorrect API Mode Selection
    - Missing execute()
    - Missing begin args
    - Range before force
    - Constraint violations (heuristic)
    """

    FIXABLE_TYPES = {
        "Incorrect API Mode Selection",
        "Constraint Violation",
        "Specification Violation",
    }

    def __init__(self, output_path="outputs/output_autofix.csv"):
        self.output_path = output_path
        os.makedirs(os.path.dirname(self.output_path), exist_ok=True)

    # ---------------------------
    # Batch Entry
    # ---------------------------

    def run_batch(self, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:

        fixes = []

        for r in records:

            payload = {
                "code_id": r["code_id"],
                "bug_line": r["bug_line"],
                "bug_type": r.get("bug_type", ""),
                "buggy_line_code": r.get("buggy_line_code", ""),
                "context": r.get("context", ""),
            }

            result = self.run(payload)
            fixes.append(result)

        if fixes:
            self._write_csv(fixes)

        return fixes

    # ---------------------------
    # Single Fix
    # ---------------------------

    def run(self, payload: Dict[str, Any]) -> Dict[str, Any]:

        logger.info(f"Agent8 started for Code ID {payload['code_id']}")

        bug_type = payload.get("bug_type", "")
        line = payload.get("buggy_line_code", "").strip()

        if not line:
            return self._no_fix(payload, "Missing buggy line")

        if bug_type not in self.FIXABLE_TYPES:
            return self._no_fix(payload, "Bug type not supported")

        fixed = line
        applied = []

        # ---------------------------
        # RDI specific rules
        # ---------------------------

        # ---- RDI_BEGIN() needs mode
        if "RDI_BEGIN()" in fixed:
            fixed = fixed.replace(
                "RDI_BEGIN()",
                "RDI_BEGIN(VECED)"
            )
            applied.append("Insert default RDI mode")

        # ---- Missing execute()
        if ".samples(" in fixed and ".execute()" not in fixed:
            fixed = fixed.rstrip(";") + ".execute();"
            applied.append("Append execute()")

        # ---- vForce before vForceRange (wrong)
        if "vForce(" in fixed and "vForceRange(" in fixed:
            if fixed.index("vForce(") < fixed.index("vForceRange("):
                fixed = re.sub(
                    r"(vForce\(.*?\))\.(vForceRange\(.*?\))",
                    r"\2.\1",
                    fixed
                )
                applied.append("Swap vForce / vForceRange")

        # ---- begin() missing arg
        if ".begin()" in fixed:
            fixed = fixed.replace(".begin()", ".begin(DEFAULT)")
            applied.append("Add default begin arg")

        if not applied:
            return self._no_fix(payload, "No domain rule triggered")

        return {
            "code_id": payload["code_id"],
            "fixed_code": fixed,
            "patched_lines": [payload["bug_line"]],
            "fix_type": "; ".join(applied),
            "confidence": round(min(0.6 + 0.15 * len(applied), 0.95), 2),
        }

    # ---------------------------
    # CSV Writer
    # ---------------------------

    def _write_csv(self, fixes: List[Dict[str, Any]]):

        with open(self.output_path, "w", newline="", encoding="utf-8") as f:

            writer = csv.writer(f)

            writer.writerow([
                "ID",
                "Patched Lines",
                "Fix Type",
                "Confidence",
                "Fixed Code",
            ])

            for item in fixes:
                writer.writerow([
                    item["code_id"],
                    ",".join(map(str, item["patched_lines"])),
                    item["fix_type"],
                    item["confidence"],
                    item["fixed_code"],
                ])

    # ---------------------------
    # No Fix
    # ---------------------------

    def _no_fix(self, payload, reason):

        return {
            "code_id": payload["code_id"],
            "fixed_code": payload.get("buggy_line_code", ""),
            "patched_lines": [],
            "fix_type": "None",
            "confidence": 0.0,
            "reason": reason,
        }

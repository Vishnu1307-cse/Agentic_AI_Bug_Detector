import re
from typing import Dict, List

try:
    from clang import cindex
    CLANG_AVAILABLE = True
except ImportError:
    CLANG_AVAILABLE = False


# ----------------------------------
# Regex patterns
# ----------------------------------

FUNC_CALL_RE = re.compile(r"\b([a-zA-Z_][a-zA-Z0-9_]*)\s*\(")
VAR_DECL_RE = re.compile(
    r"\b(int|float|double|char|bool|long|short|string)\s+([a-zA-Z_][a-zA-Z0-9_]*)"
)
CONST_RE = re.compile(r"\b\d+(\.\d+)?\b")


# ----------------------------------
# Helpers
# ----------------------------------

def split_lines(code: str) -> Dict[int, str]:
    return {
        i + 1: line.rstrip()
        for i, line in enumerate(code.splitlines())
    }


# ----------------------------------
# Agent 2
# ----------------------------------

class CodeParsingAgent:

    def __init__(self):
        self.index = None

        if CLANG_AVAILABLE:
            try:
                self.index = cindex.Index.create()
            except Exception:
                self.index = None

    # ----------------------------------

    def _parse_ast_nodes(self, code: str) -> List[dict]:

        if not self.index:
            return []

        try:
            tu = self.index.parse(
                path="temp.c",
                args=["-std=c11"],
                unsaved_files=[("temp.c", code)],
            )

            nodes = []

            def walk(node):
                if node.location.file:
                    nodes.append({
                        "kind": str(node.kind),
                        "spelling": node.spelling,
                        "line": node.location.line,
                    })

                for child in node.get_children():
                    walk(child)

            walk(tu.cursor)
            return nodes

        except Exception:
            return []

    # ----------------------------------

    def _extract_symbols(self, lines: Dict[int, str]):

        functions = []
        variables = []
        constants = []

        for ln, text in lines.items():

            for m in FUNC_CALL_RE.finditer(text):
                functions.append({
                    "name": m.group(1),
                    "line": ln,
                })

            for m in VAR_DECL_RE.finditer(text):
                variables.append({
                    "type": m.group(1),
                    "name": m.group(2),
                    "line": ln,
                })

            for m in CONST_RE.finditer(text):
                constants.append({
                    "value": m.group(),
                    "line": ln,
                })

        return functions, variables, constants

    # ----------------------------------

    def parse_code(self, code: str) -> dict:

        lines = split_lines(code)

        ast_nodes = self._parse_ast_nodes(code)

        functions, variables, constants = self._extract_symbols(lines)

        return {
            "lines": lines,
            "ast": {
                "nodes": ast_nodes,
                "functions": functions,
                "variables": variables,
                "constants": constants,
            },
        }

    # ----------------------------------

    def process(self, payload: dict):

        return {
            "code_id": payload["code_id"],
            "buggy": self.parse_code(payload["buggy_code"]),
            "correct": self.parse_code(payload["correct_code"]),
        }

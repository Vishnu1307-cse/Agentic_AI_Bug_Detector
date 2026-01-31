def normalize_code(code: str) -> str:
    if not isinstance(code, str):
        return ""
    return "\n".join(line.rstrip() for line in code.strip().splitlines())

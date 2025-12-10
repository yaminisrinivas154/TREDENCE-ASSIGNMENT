from typing import Dict, Callable, Any

ToolFunc = Callable[[dict], dict]


TOOLS: Dict[str, ToolFunc] = {}


def register_tool(name: str, func: ToolFunc) -> None:
    TOOLS[name] = func


def _detect_smells_impl(code: str) -> dict:
    """
    Very simple 'smell detection':
    Count occurrences of 'TODO' as issues.
    """
    issues = code.count("TODO")
    return {"issues": issues}


def _check_complexity_impl(code: str) -> dict:
    """
    Simple complexity proxy:
    Number of lines in the code.
    """
    complexity = len(code.splitlines())
    return {"complexity": complexity}


# Adapter functions that accept and return state dict
def detect_smells(state: dict) -> dict:
    code = state.get("code", "")
    return _detect_smells_impl(code)


def check_complexity(state: dict) -> dict:
    code = state.get("code", "")
    return _check_complexity_impl(code)


# Pre-register tools
register_tool("detect_smells", detect_smells)
register_tool("check_complexity", check_complexity)

from typing import Dict, Any
from .tools import TOOLS


async def extract_functions(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    1) Extract functions (dummy implementation)
    In a real system you'd parse the code and extract function signatures.
    """
    state["functions"] = ["func1", "func2"]
    return state


async def check_complexity_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    2) Check complexity using the registered tool.
    """
    result = TOOLS["check_complexity"](state)
    state.update(result)
    return state


async def detect_issues_node(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    3) Detect basic issues using the registered tool.
    """
    result = TOOLS["detect_smells"](state)
    state.update(result)
    return state


async def suggest_improvements(state: Dict[str, Any]) -> Dict[str, Any]:
    """
    4) Suggest improvements by computing a quality_score.

    Very simple heuristic:
    - Start from 100
    - Subtract 10 per issue
    - Subtract 0.5 * complexity
    """
    issues = state.get("issues", 0)
    complexity = state.get("complexity", 0)
    quality_score = 100 - 10 * issues - 0.5 * complexity
    if quality_score < 0:
        quality_score = 0
    state["quality_score"] = quality_score
    return state


# Map node names to functions – used by the engine
NODE_FUNCTIONS = {
    "extract": extract_functions,
    "complexity": check_complexity_node,
    "issues": detect_issues_node,
    "improve": suggest_improvements,
}

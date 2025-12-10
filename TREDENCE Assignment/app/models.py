from pydantic import BaseModel
from typing import Dict, Any, List


class GraphCreateRequest(BaseModel):
    name: str
    nodes: List[str]
    edges: Dict[str, Any]


class GraphCreateResponse(BaseModel):
    graph_id: str


class GraphRunRequest(BaseModel):
    graph_id: str
    initial_state: Dict[str, Any]


class GraphRunResponse(BaseModel):
    run_id: str
    final_state: Dict[str, Any]
    logs: List[str]

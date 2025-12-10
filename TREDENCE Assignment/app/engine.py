import uuid
import asyncio
import inspect
from typing import Dict, Any, Callable, Awaitable, List, Optional, Tuple

from .db import save_graph, load_graph, save_run
from .workflows import NODE_FUNCTIONS

LogCallback = Callable[[str], Awaitable[None]]


class WorkflowEngine:
    """
    Minimal async workflow engine:
    - Nodes: Python (async or sync) functions operating on shared state.
    - State: dict flows from node to node.
    - Edges: linear or branching.
    - Looping: via edges + global stop condition.
    """

    def __init__(self) -> None:
        self._graph_cache: Dict[str, Dict[str, Any]] = {}

    def create_graph(self, name: str, nodes: List[str], edges: Dict[str, Any]) -> str:
        graph_id = str(uuid.uuid4())
        graph = {"id": graph_id, "name": name, "nodes": nodes, "edges": edges}
        self._graph_cache[graph_id] = graph
        save_graph(graph_id, name, nodes, edges)
        return graph_id

    def get_graph(self, graph_id: str) -> Dict[str, Any]:
        if graph_id in self._graph_cache:
            return self._graph_cache[graph_id]

        db_graph = load_graph(graph_id)
        if not db_graph:
            raise ValueError(f"Graph {graph_id} not found")

        self._graph_cache[graph_id] = db_graph
        return db_graph

    async def _run_node_func(self, node_name: str, state: Dict[str, Any]) -> Dict[str, Any]:
        func = NODE_FUNCTIONS.get(node_name)
        if func is None:
            raise ValueError(f"No function registered for node '{node_name}'")

        if inspect.iscoroutinefunction(func):
            result = await func(state)
        else:
            result = await asyncio.to_thread(func, state)

        return result or state

    async def run_graph(
        self,
        graph_id: str,
        initial_state: Dict[str, Any],
        log_callback: Optional[LogCallback] = None,
        max_steps: int = 100,
    ) -> Tuple[str, Dict[str, Any], List[str]]:

        graph = self.get_graph(graph_id)
        nodes = graph["nodes"]
        edges = graph["edges"]

        if not nodes:
            raise ValueError("Graph has no nodes")

        run_id = str(uuid.uuid4())
        state = dict(initial_state)
        logs: List[str] = []
        current = nodes[0]

        async def log(msg: str) -> None:
            logs.append(msg)
            if log_callback:
                await log_callback(msg)

        for step in range(max_steps):
            if current is None:
                await log(f"Stopping: reached end at step {step}")
                break

            await log(f"Step {step} – running node: {current}")
            state = await self._run_node_func(current, state)

            threshold = state.get("threshold")
            quality_score = state.get("quality_score")

            if threshold is not None and quality_score is not None:
                if quality_score >= threshold:
                    await log(
                        f"Stopping: quality_score={quality_score} >= threshold={threshold}"
                    )
                    break

            edge_conf = edges.get(current)

            if isinstance(edge_conf, str) or edge_conf is None:
                current = edge_conf

            elif isinstance(edge_conf, dict):
                cond_key = edge_conf.get("condition_key")
                cond_threshold = edge_conf.get("threshold", 0)
                true_next = edge_conf.get("true")
                false_next = edge_conf.get("false")

                cond_value = state.get(cond_key, 0)

                if cond_value >= cond_threshold:
                    await log(
                        f"Branch: {cond_key}={cond_value} >= {cond_threshold} -> {true_next}"
                    )
                    current = true_next
                else:
                    await log(
                        f"Branch: {cond_key}={cond_value} < {cond_threshold} -> {false_next}"
                    )
                    current = false_next
            else:
                raise ValueError(f"Unsupported edge config for node '{current}'")

        save_run(run_id, graph_id, state)
        return run_id, state, logs

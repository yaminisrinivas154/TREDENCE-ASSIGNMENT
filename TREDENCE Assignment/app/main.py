import json
from typing import Dict, Any

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException

from .engine import WorkflowEngine
from .models import (
    GraphCreateRequest,
    GraphCreateResponse,
    GraphRunRequest,
    GraphRunResponse,
)
from .db import init_db, load_run

app = FastAPI(title="AI Agent Workflow Engine")
engine = WorkflowEngine()


@app.on_event("startup")
def on_startup() -> None:
    # Initialize SQLite tables
    init_db()


@app.post("/graph/create", response_model=GraphCreateResponse)
async def create_graph(req: GraphCreateRequest) -> GraphCreateResponse:
    """
    Create a new workflow graph.

    Request: name, nodes, edges
    Response: graph_id
    """
    graph_id = engine.create_graph(req.name, req.nodes, req.edges)
    return GraphCreateResponse(graph_id=graph_id)


@app.post("/graph/run", response_model=GraphRunResponse)
async def run_graph(req: GraphRunRequest) -> GraphRunResponse:
    """
    Run an existing graph once, starting from its first node.
    Executes asynchronously and returns final state and logs.
    """
    try:
        run_id, final_state, logs = await engine.run_graph(
            req.graph_id, req.initial_state
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    return GraphRunResponse(run_id=run_id, final_state=final_state, logs=logs)


@app.get("/graph/state/{run_id}")
async def get_state(run_id: str) -> Dict[str, Any]:
    """
    Return the final (or latest stored) state of a workflow run.
    """
    state = load_run(run_id)
    if state is None:
        raise HTTPException(status_code=404, detail="Run not found")
    return {"run_id": run_id, "state": state}


@app.websocket("/graph/run-stream")
async def run_graph_stream(websocket: WebSocket):
    """
    WebSocket endpoint to stream logs for a workflow run.

    Protocol:
    - Client connects.
    - Client sends a single JSON message:
      {
        "graph_id": "...",
        "initial_state": { ... }
      }
    - Server streams log lines as text frames.
    - After completion, server sends a final JSON message:
      {
        "type": "final",
        "run_id": "...",
        "final_state": { ... }
      }
    - Then closes the connection.
    """
    await websocket.accept()
    try:
        data = await websocket.receive_text()
        payload = json.loads(data)
        graph_id = payload["graph_id"]
        initial_state = payload.get("initial_state", {})

        async def log_callback(msg: str):
            await websocket.send_text(msg)

        run_id, final_state, _ = await engine.run_graph(
            graph_id, initial_state, log_callback=log_callback
        )

        await websocket.send_text(
            json.dumps(
                {
                    "type": "final",
                    "run_id": run_id,
                    "final_state": final_state,
                }
            )
        )
    except WebSocketDisconnect:
        # Client disconnected mid-run; nothing special to do
        return
    except Exception as e:
        await websocket.send_text(json.dumps({"type": "error", "detail": str(e)}))
    finally:
        await websocket.close()

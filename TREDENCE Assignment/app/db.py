import sqlite3
from pathlib import Path
import json
from typing import Any, Dict, List, Optional

DB_PATH = Path(__file__).parent / "workflow.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create tables if they don't exist."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS graphs (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            nodes TEXT NOT NULL,   -- JSON list
            edges TEXT NOT NULL    -- JSON dict
        );
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS runs (
            id TEXT PRIMARY KEY,
            graph_id TEXT NOT NULL,
            state TEXT NOT NULL,   -- JSON dict
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        """
    )

    conn.commit()
    conn.close()


def save_graph(graph_id: str, name: str, nodes: List[str], edges: Dict[str, Any]) -> None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO graphs (id, name, nodes, edges) VALUES (?, ?, ?, ?)",
        (graph_id, name, json.dumps(nodes), json.dumps(edges)),
    )
    conn.commit()
    conn.close()


def load_graph(graph_id: str) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM graphs WHERE id = ?", (graph_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return None
    return {
        "id": row["id"],
        "name": row["name"],
        "nodes": json.loads(row["nodes"]),
        "edges": json.loads(row["edges"]),
    }


def save_run(run_id: str, graph_id: str, state: Dict[str, Any]) -> None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT OR REPLACE INTO runs (id, graph_id, state) VALUES (?, ?, ?)",
        (run_id, graph_id, json.dumps(state)),
    )
    conn.commit()
    conn.close()


def load_run(run_id: str) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT state FROM runs WHERE id = ?", (run_id,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return None
    return json.loads(row["state"])

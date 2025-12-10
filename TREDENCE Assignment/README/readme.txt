# TREDENCE (AI ENGINEER INTERN) ASSIGNMENT 

This repository implements a minimal **agent workflow / graph engine** using **FastAPI**.

It follows the assignment requirements:

- Nodes are Python functions that read and update a **shared state**.
- Graphs define a sequence of nodes plus simple **branching** and **looping**.
- State flows from one node to the next as a Python `dict`.
- One example workflow is fully implemented:
  - **Option A: Code Review Mini-Agent**
    1. Extract functions
    2. Check complexity
    3. Detect basic issues
    4. Suggest improvements
    5. Loop until `quality_score >= threshold`

No ML is used; logic is fully rule-based.

---

## How to Run

```bash
pip install -r requirements.txt

uvicorn app.main:app --reload

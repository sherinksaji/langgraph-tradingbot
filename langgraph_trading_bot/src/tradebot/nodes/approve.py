from __future__ import annotations
from tradebot.state import State


def approve_node(state: State) -> State:
    # This node exists to pause the graph in Step 2.
    # We'll implement the actual pause via LangGraph interrupt in graph.py.
    state.logs.append("[approve] Waiting for approval step.")
    return state

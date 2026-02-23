from __future__ import annotations

from dotenv import load_dotenv

load_dotenv()

from tradebot.graph import build_graph
from tradebot.state import State
from graphviz import Digraph

THREAD_ID = "paper-bot-dev-1"  # any stable string you want


def print_summary(out: State) -> None:
    print("\n--- MARKET ---")
    print(out.market.timestamp)
    for k, v in out.market.prices.items():
        print(k, v)

    print("\n--- PORTFOLIO ---")
    print("cash:", out.portfolio.cash)
    print("equity:", out.portfolio.equity)

    print("\n--- PROPOSALS (LLM) ---")
    # Print EVERYTHING including reason so it never looks “empty”
    for p in out.proposal_set.proposals:
        print(f"{p.symbol} {p.action} {p.notional:.2f} - {p.reason}")

    print("\n--- RISK ---")
    for d in out.risk_check.decisions:
        if d.final_notional > 0 or not d.approved:
            print(
                d.symbol,
                "approved:",
                d.approved,
                "final_notional:",
                d.final_notional,
                "reasons:",
                d.reasons,
            )


def main():
    app = build_graph()

    png_bytes = app.get_graph().draw_mermaid_png()
    with open("graph.png", "wb") as f:
        f.write(png_bytes)

    print("Graph diagram saved as graph.png")

    # This config is what ties runs together for resume.
    config = {"configurable": {"thread_id": THREAD_ID}}

    # 1) First invoke: runs until interrupt_before=["execute"]
    out1_raw = app.invoke(State(), config=config)
    out1 = State.model_validate(out1_raw)

    print_summary(out1)

    approve = (
        input("\nApprove execution? Type YES to continue, anything else to cancel: ")
        .strip()
        .upper()
    )
    if approve != "YES":
        print("Cancelled. No orders placed.")
        return

    # 2) Resume: continue from checkpoint for the SAME thread_id
    #
    # In most LangGraph versions with checkpointer, resuming is done by
    # invoking with `None` and the same config.
    try:
        out2_raw = app.invoke(None, config=config)
    except TypeError:
        # Some versions expect an explicit resume Command
        from langgraph.types import Command

        out2_raw = app.invoke(Command(resume=True), config=config)

    out2 = State.model_validate(out2_raw)

    print("\n--- ORDERS ---")
    if not out2.orders:
        print("(none)")
    else:
        for o in out2.orders:
            print(o.symbol, o.action, o.notional, o.status, o.detail)

    print("\n--- LOGS ---")
    for line in out2.logs:
        print(line)

    print("\n--- MEMORY ---")
    for line in out2.memory:
        print(line)

    print("test")
    for p in out2.proposal_set.proposals:
        print(p.symbol, p.action, p.notional, p.confidence, "-", p.reason)


if __name__ == "__main__":
    main()

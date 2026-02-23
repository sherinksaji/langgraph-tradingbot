from __future__ import annotations

from openai import OpenAI
from tradebot.state import State, Proposal, ProposalSet
from tradebot.schemas import TradePlan

client = OpenAI()

SYSTEM = """You are a cautious trading assistant for PAPER trading.
You must prioritize risk control and clarity.

Rules:
- Only consider these symbols: {symbols}
- Use USD notional sizing.
- Return JSON that conforms to the provided schema.
- Prefer HOLD unless you have a clear, simple reason.
- If you propose BUY/SELL, use very small notional (e.g., 10 to 25 USD) for early testing.
- At most ONE non-HOLD trade idea in the whole plan.
- For each symbol, include a confidence number from 0.0 to 1.0.
- Only propose BUY/SELL if confidence >= 0.70, otherwise return HOLD.
- IMPORTANT: confidence must be returned in the JSON field "confidence" (not written inside the reason text).
"""


def _build_prompt(state: State) -> str:
    prices = state.market.prices
    equity = state.portfolio.equity or state.portfolio.cash
    lines = [f"Portfolio equity: {equity}", "Latest prices:"]
    for s in state.config.symbols:
        if s in prices:
            lines.append(f"- {s}: {prices[s]}")
    lines.append("\nTask: Propose at most ONE trade (BUY or SELL) or HOLD all.")
    lines.append("If unsure, HOLD.")
    return "\n".join(lines)


def strategy_node(state: State) -> State:
    # Ensure portfolio is available; if execute node runs later, we may still have 0 here.
    # That's fine for Step 2 — we mainly use prices and keep notional small.
    symbols = state.config.symbols

    resp = client.responses.parse(
        model="gpt-4.1-mini",
        input=[
            {"role": "system", "content": SYSTEM.format(symbols=", ".join(symbols))},
            {"role": "user", "content": _build_prompt(state)},
        ],
        text_format=TradePlan,
    )

    plan: TradePlan = resp.output_parsed

    # Enforce: at most ONE non-HOLD idea (extra safety)
    non_hold = [i for i in plan.ideas if i.action != "HOLD" and i.notional > 0]
    if len(non_hold) > 1:
        # keep only the first non-hold; rest become HOLD
        kept = non_hold[0]
        ideas = []
        for i in plan.ideas:
            if i.symbol == kept.symbol and i.action == kept.action:
                ideas.append(i)
            else:
                ideas.append(
                    i.model_copy(
                        update={
                            "action": "HOLD",
                            "notional": 0.0,
                            "reason": "Safety: only 1 trade allowed",
                        }
                    )
                )
        plan = plan.model_copy(update={"ideas": ideas})

    proposals = []
    for sym in symbols:
        # default HOLD
        match = next((i for i in plan.ideas if i.symbol == sym), None)
        if match is None:
            proposals.append(
                Proposal(
                    symbol=sym,
                    action="HOLD",
                    notional=0.0,
                    confidence=0.0,
                    reason="No idea provided",
                )
            )
        else:
            proposals.append(
                Proposal(
                    symbol=match.symbol,
                    action=match.action,
                    notional=float(match.notional),
                    confidence=float(match.confidence),
                    reason=match.reason,
                )
            )

    state.proposal_set = ProposalSet(proposals=proposals)
    state.logs.append("[strategy] LLM generated proposals (structured).")
    return state

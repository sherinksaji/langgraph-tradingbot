from tradebot.state import State, RiskDecision, RiskCheck


def risk_node(state: State) -> State:
    equity = (
        state.portfolio.equity if state.portfolio.equity > 0 else state.portfolio.cash
    )
    if equity <= 0:
        equity = 0.0

    decisions = []
    max_pos = state.config.risk.max_position_pct

    MAX_TEST_NOTIONAL = 25.0
    MIN_CONFIDENCE = 0.1  # ✅ ADD THIS HERE (near top)

    for p in state.proposal_set.proposals:
        reasons = []
        final_notional = p.notional
        approved = True

        if p.action in ("BUY", "SELL"):

            # --- position size cap ---
            if equity > 0:
                cap = max_pos * equity
                if p.notional > cap:
                    reasons.append(
                        f"Resized: {p.notional:.2f} -> {cap:.2f} (max_position_pct={max_pos:.2%})"
                    )
                    final_notional = cap

            # --- hard test cap ---
            if final_notional > MAX_TEST_NOTIONAL:
                reasons.append(
                    f"Hard cap applied: {final_notional:.2f} -> {MAX_TEST_NOTIONAL:.2f}"
                )
                final_notional = MAX_TEST_NOTIONAL

            # ✅ ADD CONFIDENCE GATE RIGHT HERE
            if getattr(p, "confidence", 0.0) < MIN_CONFIDENCE:
                approved = False
                final_notional = 0.0
                reasons.append(
                    f"Rejected: confidence {getattr(p,'confidence',0.0):.2f} < {MIN_CONFIDENCE:.2f}"
                )

        decisions.append(
            RiskDecision(
                symbol=p.symbol,
                approved=approved,
                final_notional=float(final_notional),
                reasons=reasons,
            )
        )

    state.risk_check = RiskCheck(decisions=decisions)
    state.logs.append("[risk] Applied risk checks (resize if needed).")
    return state

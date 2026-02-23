from __future__ import annotations

from tradebot.state import State, OrderRecord
from tradebot.alpaca_client import get_trading_client

from alpaca.trading.requests import MarketOrderRequest
from alpaca.trading.enums import OrderSide, TimeInForce


def execute_node(state: State) -> State:
    tc = get_trading_client()

    # ✅ absolute safety
    if state.config.dry_run:
        state.logs.append("[execute] Dry-run enabled: no orders placed.")
        return state

    decisions_by_symbol = {d.symbol: d for d in state.risk_check.decisions}

    placed = 0
    for p in state.proposal_set.proposals:
        if p.action == "HOLD":
            continue

        d = decisions_by_symbol.get(p.symbol)
        if not d:
            state.logs.append(f"[execute] Skipped {p.symbol}: no risk decision found.")
            continue
        if not d.approved or d.final_notional <= 0:
            state.logs.append(f"[execute] Skipped {p.symbol}: not approved by risk.")
            continue

        side = OrderSide.BUY if p.action == "BUY" else OrderSide.SELL
        notional = round(float(d.final_notional), 2)

        req = MarketOrderRequest(
            symbol=p.symbol,
            notional=notional,  # ✅ NOTIONAL sizing
            side=side,
            time_in_force=TimeInForce.DAY,  # day market order
        )

        try:
            order = tc.submit_order(req)
            state.orders.append(
                OrderRecord(
                    symbol=p.symbol,
                    action=p.action,
                    notional=notional,
                    status="submitted",
                    detail={
                        "id": getattr(order, "id", None),
                        "client_order_id": getattr(order, "client_order_id", None),
                    },
                )
            )
            placed += 1
        except Exception as e:
            state.orders.append(
                OrderRecord(
                    symbol=p.symbol,
                    action=p.action,
                    notional=notional,
                    status="error",
                    detail={"error": str(e)},
                )
            )

    state.logs.append(f"[execute] Placed {placed} order(s) on Alpaca paper.")
    return state

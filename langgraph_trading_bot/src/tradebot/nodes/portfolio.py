from __future__ import annotations

from tradebot.state import State, Position
from tradebot.alpaca_client import get_trading_client


def portfolio_node(state: State) -> State:
    tc = get_trading_client()

    acct = tc.get_account()
    # Alpaca returns strings for money fields
    state.portfolio.cash = float(acct.cash)
    state.portfolio.equity = float(acct.equity)

    positions = tc.get_all_positions()
    state.portfolio.positions = {
        p.symbol: Position(
            symbol=p.symbol,
            qty=float(p.qty),
            avg_entry_price=(
                float(p.avg_entry_price) if p.avg_entry_price is not None else None
            ),
        )
        for p in positions
    }

    state.logs.append("[portfolio] Loaded account + positions from Alpaca.")
    return state

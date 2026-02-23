from datetime import datetime, timezone
from alpaca.data.requests import StockLatestTradeRequest
from tradebot.alpaca_client import get_data_client
from tradebot.state import State


def market_node(state: State) -> State:
    client = get_data_client()
    symbols = state.config.symbols

    req = StockLatestTradeRequest(symbol_or_symbols=symbols)
    latest = client.get_stock_latest_trade(req)

    prices = {}
    for sym in symbols:
        trade = latest.get(sym)
        if trade and trade.price is not None:
            prices[sym] = float(trade.price)

    state.market.prices = prices
    state.market.timestamp = datetime.now(timezone.utc).isoformat()
    state.logs.append(
        f"[market] Pulled latest prices for {len(prices)}/{len(symbols)} symbols."
    )
    return state

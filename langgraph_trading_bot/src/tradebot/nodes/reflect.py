from tradebot.state import State


def reflect_node(state: State) -> State:
    # Step 1: simple reflection/logging
    prices = state.market.prices
    state.memory.append(
        f"Run complete. Got prices for {len(prices)} symbols. Dry-run={state.config.dry_run}."
    )
    state.logs.append("[reflect] Added simple memory note.")
    return state

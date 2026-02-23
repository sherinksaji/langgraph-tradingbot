from langgraph.graph import StateGraph, END
from tradebot.state import State
from tradebot.nodes.market import market_node
from tradebot.nodes.strategy import strategy_node
from tradebot.nodes.risk import risk_node
from tradebot.nodes.approve import approve_node
from tradebot.nodes.execute import execute_node
from tradebot.nodes.reflect import reflect_node
from tradebot.nodes.portfolio import portfolio_node
from langgraph.checkpoint.memory import MemorySaver


def build_graph():
    g = StateGraph(State)

    g.add_node("market", market_node)
    g.add_node("portfolio", portfolio_node)
    g.add_node("strategy", strategy_node)
    g.add_node("risk", risk_node)
    g.add_node("approve", approve_node)
    g.add_node("execute", execute_node)
    g.add_node("reflect", reflect_node)

    g.set_entry_point("market")
    g.add_edge("market", "portfolio")
    g.add_edge("portfolio", "strategy")
    g.add_edge("strategy", "risk")
    g.add_edge("risk", "approve")
    g.add_edge("approve", "execute")
    g.add_edge("execute", "reflect")
    g.add_edge("reflect", END)

    # 🔥 This pauses execution right before execute_node
    checkpointer = MemorySaver()
    return g.compile(checkpointer=checkpointer, interrupt_before=["execute"])

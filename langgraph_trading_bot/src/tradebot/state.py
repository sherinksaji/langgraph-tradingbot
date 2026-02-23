from __future__ import annotations
from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field


Action = Literal["BUY", "SELL", "HOLD"]


class RiskLimits(BaseModel):
    max_position_pct: float = 0.05  # 5% of equity per trade
    max_exposure_pct: float = 0.20  # 20% of equity per symbol exposure (optional)
    daily_loss_limit_pct: float = 0.02  # 2% daily stop (optional)


class Config(BaseModel):
    symbols: List[str] = Field(
        default_factory=lambda: ["AAPL", "TSLA", "NVDA", "SPY", "MSFT"]
    )
    sizing_mode: Literal["NOTIONAL"] = "NOTIONAL"
    dry_run: bool = False
    risk: RiskLimits = Field(default_factory=RiskLimits)


class Market(BaseModel):
    # latest trade price per symbol
    prices: Dict[str, float] = Field(default_factory=dict)
    timestamp: Optional[str] = None


class Position(BaseModel):
    symbol: str
    qty: float
    avg_entry_price: Optional[float] = None


class Portfolio(BaseModel):
    cash: float = 0.0
    equity: float = 0.0
    positions: Dict[str, Position] = Field(default_factory=dict)


class Proposal(BaseModel):
    symbol: str
    action: Action
    notional: float = 0.0  # dollars
    confidence: float = 0.0  # ✅ 0.0 to 1.0
    reason: str = ""


class ProposalSet(BaseModel):
    proposals: List[Proposal] = Field(default_factory=list)


class RiskDecision(BaseModel):
    symbol: str
    approved: bool
    final_notional: float
    reasons: List[str] = Field(default_factory=list)


class RiskCheck(BaseModel):
    decisions: List[RiskDecision] = Field(default_factory=list)


class OrderRecord(BaseModel):
    symbol: str
    action: Action
    notional: float
    status: str
    detail: Dict[str, Any] = Field(default_factory=dict)


class State(BaseModel):
    config: Config = Field(default_factory=Config)
    market: Market = Field(default_factory=Market)
    portfolio: Portfolio = Field(default_factory=Portfolio)
    proposal_set: ProposalSet = Field(default_factory=ProposalSet)
    risk_check: RiskCheck = Field(default_factory=RiskCheck)
    orders: List[OrderRecord] = Field(default_factory=list)
    memory: List[str] = Field(default_factory=list)
    logs: List[str] = Field(default_factory=list)

from __future__ import annotations
from typing import List, Literal
from pydantic import BaseModel, Field

Action = Literal["BUY", "SELL", "HOLD"]


class TradeIdea(BaseModel):
    symbol: str
    action: Action
    notional: float = Field(ge=0, description="USD notional amount. 0 for HOLD.")
    confidence: float = Field(ge=0.0, le=1.0)  # ✅ ADD THIS
    reason: str = Field(min_length=1, max_length=300)


class TradePlan(BaseModel):
    # Step 2: only allow max 1 non-HOLD trade per run
    ideas: List[TradeIdea] = Field(default_factory=list, max_length=5)

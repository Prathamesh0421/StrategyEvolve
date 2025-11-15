from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from enum import Enum


class TradeType(str, Enum):
    BUY = "buy"
    SELL = "sell"


class TradeSource(str, Enum):
    STRATEGY = "strategy"
    USER_OVERRIDE = "user_override"
    USER_MANUAL = "user_manual"


class Trade(BaseModel):
    """Trade execution model."""
    id: str
    symbol: str
    trade_type: TradeType
    quantity: float
    price: float
    timestamp: datetime
    source: TradeSource
    strategy_id: Optional[str] = None
    user_reasoning: Optional[str] = None  # Why user made this decision
    pnl: Optional[float] = None
    pnl_percentage: Optional[float] = None


class UserBehavior(BaseModel):
    """User trading behavior pattern."""
    user_id: str = "default"
    total_trades: int
    override_rate: float  # How often user overrides strategy
    risk_tolerance: float  # Learned from position sizes
    preferred_holding_period: float  # Average days
    emotional_patterns: dict  # Discovered by Fastino
    learned_edge: Optional[str] = None  # Fastino-discovered insight

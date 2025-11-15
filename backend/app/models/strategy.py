from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class StrategyParams(BaseModel):
    """Trading strategy parameters."""
    short_window: int = 10
    long_window: int = 50
    stop_loss: float = 0.02
    take_profit: float = 0.05
    position_size: float = 0.1


class BacktestMetrics(BaseModel):
    """Backtesting performance metrics."""
    total_return: float
    sharpe_ratio: float
    max_drawdown: float
    win_rate: float
    num_trades: int
    avg_trade_return: float


class Strategy(BaseModel):
    """Trading strategy model."""
    id: str
    name: str
    description: str
    params: StrategyParams
    metrics: Optional[BacktestMetrics] = None
    generation: int = 0
    parent_id: Optional[str] = None
    created_at: datetime = datetime.now()
    is_active: bool = False


class StrategyEvolution(BaseModel):
    """Strategy evolution history."""
    strategy_id: str
    generation: int
    metrics: BacktestMetrics
    timestamp: datetime
    improvement: float  # percentage improvement from parent

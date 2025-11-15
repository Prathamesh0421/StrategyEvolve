from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class MarketData(BaseModel):
    """Market price data point."""
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float


class NewsItem(BaseModel):
    """Market news item from LinkUp."""
    title: str
    summary: str
    url: str
    published_at: datetime
    sentiment: Optional[float] = None  # -1 to 1
    relevance_score: Optional[float] = None


class MarketContext(BaseModel):
    """Market context for decision making."""
    symbol: str
    current_price: float
    recent_news: List[NewsItem]
    sentiment_score: float
    volatility: float
    trend: str  # "bullish", "bearish", "neutral"

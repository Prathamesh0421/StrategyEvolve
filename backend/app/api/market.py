from fastapi import APIRouter, HTTPException
from typing import List
from app.models.market import NewsItem, MarketContext
from app.services.linkup_service import LinkUpService

router = APIRouter()

linkup_service = LinkUpService()


@router.get("/news/{symbol}", response_model=List[NewsItem])
async def get_news(symbol: str, limit: int = 10):
    """Get real-time news for a symbol using LinkUp."""
    try:
        news = await linkup_service.search_news(f"{symbol} stock news", limit=limit)
        return news
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch news: {str(e)}")


@router.get("/sentiment/{symbol}")
async def get_sentiment(symbol: str):
    """Get market sentiment for a symbol."""
    try:
        sentiment = await linkup_service.get_sentiment(symbol)
        return {
            "symbol": symbol,
            "sentiment": sentiment,
            "interpretation": (
                "bullish" if sentiment > 0.3 else
                "bearish" if sentiment < -0.3 else
                "neutral"
            )
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get sentiment: {str(e)}")


@router.get("/context/{symbol}", response_model=MarketContext)
async def get_market_context(symbol: str, current_price: float):
    """Get comprehensive market context for decision making."""
    try:
        context = await linkup_service.get_market_context(symbol, current_price)
        return context
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get market context: {str(e)}")


@router.get("/earnings/{symbol}")
async def get_earnings_events(symbol: str):
    """Check for earnings events."""
    try:
        events = await linkup_service.check_earnings_events(symbol)
        return {
            "symbol": symbol,
            "earnings_events": events,
            "has_upcoming_earnings": len(events) > 0
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get earnings events: {str(e)}")


@router.get("/macro/context")
async def get_macro_context():
    """Get broader market and macro context."""
    try:
        macro = await linkup_service.analyze_macro_context()
        return {
            "macro_context": macro,
            "timestamp": "2024-01-01T00:00:00"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get macro context: {str(e)}")

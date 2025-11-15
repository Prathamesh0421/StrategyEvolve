import httpx
from typing import List, Dict, Any
from datetime import datetime
from app.core.config import get_settings
from app.models.market import NewsItem, MarketContext
from app.services.evolution_logger import get_evolution_logger

settings = get_settings()


class LinkUpService:
    """Service for LinkUp real-time market intelligence."""

    def __init__(self):
        self.api_key = settings.linkup_api_key
        self.base_url = "https://api.linkup.so/v1"
        self.logger = get_evolution_logger()

    async def search_news(
        self,
        query: str,
        limit: int = 10,
        depth: str = "standard"
    ) -> List[NewsItem]:
        """Search for real-time market news and information.

        Args:
            query: Search query (e.g., "AAPL earnings", "tech sector news")
            limit: Number of results
            depth: Search depth - "standard" or "deep"
        """
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.base_url}/search",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "query": query,
                        "limit": limit,
                        "depth": depth,
                        "outputType": "structured"
                    }
                )
                response.raise_for_status()
                data = response.json()

                # Parse LinkUp response into NewsItems
                news_items = []
                for result in data.get("results", []):
                    news_items.append(NewsItem(
                        title=result.get("title", ""),
                        summary=result.get("content", "")[:500],
                        url=result.get("url", ""),
                        published_at=datetime.fromisoformat(
                            result.get("publishedDate", datetime.now().isoformat())
                        ),
                        relevance_score=result.get("score", 0.5)
                    ))

                # Log the API call
                top_headlines = [item.title for item in news_items[:3]]
                self.logger.log_linkup_call(
                    endpoint="search",
                    query=query,
                    num_results=len(news_items),
                    top_headlines=top_headlines,
                    success=True
                )

                return news_items
        except Exception as e:
            # Log the error
            self.logger.log_linkup_call(
                endpoint="search",
                query=query,
                success=False,
                error=str(e)
            )
            raise

    async def get_sentiment(self, symbol: str) -> float:
        """Get market sentiment for a symbol using LinkUp search.

        Returns sentiment score from -1 (bearish) to 1 (bullish).
        """
        query = f"{symbol} stock market sentiment news analysis"
        news = await self.search_news(query, limit=20)

        # Simple sentiment analysis based on keywords
        # In production, would use LLM or sentiment API
        positive_keywords = ["bullish", "gains", "rally", "positive", "upgrade", "beat"]
        negative_keywords = ["bearish", "losses", "decline", "negative", "downgrade", "miss"]

        positive_count = 0
        negative_count = 0

        for item in news:
            text = (item.title + " " + item.summary).lower()
            positive_count += sum(1 for kw in positive_keywords if kw in text)
            negative_count += sum(1 for kw in negative_keywords if kw in text)

        total = positive_count + negative_count
        if total == 0:
            return 0.0

        return (positive_count - negative_count) / total

    async def check_earnings_events(self, symbol: str) -> List[Dict[str, Any]]:
        """Check for upcoming or recent earnings events."""
        query = f"{symbol} earnings report announcement date"
        news = await self.search_news(query, limit=5, depth="deep")

        # Extract earnings-related events
        events = []
        for item in news:
            if "earnings" in item.title.lower() or "earnings" in item.summary.lower():
                events.append({
                    "title": item.title,
                    "date": item.published_at,
                    "url": item.url
                })

        return events

    async def get_market_context(self, symbol: str, current_price: float) -> MarketContext:
        """Get comprehensive market context for decision making."""
        # Fetch news and sentiment in parallel
        news = await self.search_news(f"{symbol} latest news", limit=10)
        sentiment = await self.get_sentiment(symbol)

        # Determine trend based on sentiment
        if sentiment > 0.3:
            trend = "bullish"
        elif sentiment < -0.3:
            trend = "bearish"
        else:
            trend = "neutral"

        return MarketContext(
            symbol=symbol,
            current_price=current_price,
            recent_news=news,
            sentiment_score=sentiment,
            volatility=0.15,  # Would calculate from price data
            trend=trend
        )

    async def analyze_macro_context(self) -> Dict[str, Any]:
        """Analyze broader market and macro conditions."""
        queries = [
            "stock market trend today",
            "federal reserve interest rates",
            "economic indicators recession"
        ]

        macro_context = {}
        for query in queries:
            news = await self.search_news(query, limit=5)
            macro_context[query] = news

        return macro_context

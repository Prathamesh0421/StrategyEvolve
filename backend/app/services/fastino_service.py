import httpx
from typing import List, Dict, Any, Optional
from app.core.config import get_settings
from app.models.trade import Trade
from app.services.evolution_logger import get_evolution_logger

settings = get_settings()


class FastinoService:
    """Service for Fastino AI integration - behavioral learning."""

    def __init__(self):
        self.api_key = settings.fastino_api_key
        self.base_url = "https://api.fastino.ai/v1"
        self.user_id = "default_user"
        self.logger = get_evolution_logger()

    async def register_user(self) -> Dict[str, Any]:
        """Register user in Fastino for personalized learning."""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/register",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={"user_id": self.user_id}
            )
            response.raise_for_status()
            return response.json()

    async def ingest_trade(self, trade: Trade) -> Dict[str, Any]:
        """Ingest user trade for behavioral learning."""
        trade_data = {
            "user_id": self.user_id,
            "content": {
                "trade_id": trade.id,
                "symbol": trade.symbol,
                "type": trade.trade_type,
                "quantity": trade.quantity,
                "price": trade.price,
                "timestamp": trade.timestamp.isoformat(),
                "source": trade.source,
                "reasoning": trade.user_reasoning or "",
                "pnl": trade.pnl,
            },
            "metadata": {
                "strategy_id": trade.strategy_id,
                "source": trade.source
            }
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/ingest",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json=trade_data
            )
            response.raise_for_status()
            return response.json()

    async def discover_patterns(self, query: str) -> Dict[str, Any]:
        """Use Fastino Stage 3 to discover user behavioral patterns.

        Stage 3 is agentic search that finds non-obvious patterns.
        """
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.base_url}/query",
                    headers={"Authorization": f"Bearer {self.api_key}"},
                    json={
                        "user_id": self.user_id,
                        "query": query,
                        "stage": 3,  # Agentic search
                        "max_results": 10
                    }
                )
                response.raise_for_status()
                result = response.json()

                # Log the API call
                self.logger.log_fastino_call(
                    endpoint="query",
                    query=query,
                    stage=3,
                    response_summary=result.get("answer", "")[:200] if result.get("answer") else None,
                    success=True
                )

                return result
        except Exception as e:
            # Log the error
            self.logger.log_fastino_call(
                endpoint="query",
                query=query,
                stage=3,
                success=False,
                error=str(e)
            )
            raise

    async def get_user_edge(self) -> Optional[str]:
        """Query Fastino to discover user's unique trading edge."""
        patterns = await self.discover_patterns(
            "What are the key patterns in my successful trades? "
            "What makes my winning trades different from losing ones? "
            "What is my unique trading edge?"
        )

        if patterns and "answer" in patterns:
            return patterns["answer"]
        return None

    async def get_risk_tolerance(self) -> float:
        """Learn user's risk tolerance from past trades."""
        patterns = await self.discover_patterns(
            "What is my typical position size and risk tolerance based on my trading history?"
        )

        # Parse response to extract risk tolerance (0-1 scale)
        # Default to moderate risk
        return 0.5

    async def should_override_strategy(
        self,
        symbol: str,
        suggested_action: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Query if user would typically override this strategy decision."""
        query = (
            f"Given my past trading behavior, would I typically "
            f"{suggested_action} {symbol} in this context: {context}? "
            f"Should I override the strategy recommendation?"
        )

        result = await self.discover_patterns(query)
        return {
            "should_override": False,  # Parse from result
            "confidence": 0.7,
            "reasoning": result.get("answer", "")
        }

from fastapi import APIRouter, HTTPException
from typing import List
from datetime import datetime
import uuid
from app.models.trade import Trade, TradeType, TradeSource
from app.services.fastino_service import FastinoService

router = APIRouter()

# In-memory storage
trades_db = {}
fastino_service = FastinoService()


@router.get("/", response_model=List[Trade])
async def get_trades():
    """Get all trades."""
    return sorted(trades_db.values(), key=lambda t: t.timestamp, reverse=True)


@router.get("/{trade_id}", response_model=Trade)
async def get_trade(trade_id: str):
    """Get a specific trade."""
    if trade_id not in trades_db:
        raise HTTPException(status_code=404, detail="Trade not found")
    return trades_db[trade_id]


@router.post("/", response_model=Trade)
async def create_trade(trade: Trade):
    """Create a new trade and ingest into Fastino for learning."""
    if not trade.id:
        trade.id = str(uuid.uuid4())
    if not trade.timestamp:
        trade.timestamp = datetime.now()

    trades_db[trade.id] = trade

    # Ingest into Fastino for behavioral learning
    try:
        await fastino_service.ingest_trade(trade)
    except Exception as e:
        # Continue even if Fastino ingestion fails
        print(f"Fastino ingestion failed: {e}")

    return trade


@router.post("/execute")
async def execute_trade(
    symbol: str,
    trade_type: TradeType,
    quantity: float,
    price: float,
    source: TradeSource = TradeSource.STRATEGY,
    strategy_id: str = None,
    user_reasoning: str = None
):
    """Execute a trade (simulated)."""
    trade = Trade(
        id=str(uuid.uuid4()),
        symbol=symbol,
        trade_type=trade_type,
        quantity=quantity,
        price=price,
        timestamp=datetime.now(),
        source=source,
        strategy_id=strategy_id,
        user_reasoning=user_reasoning
    )

    trades_db[trade.id] = trade

    # Ingest into Fastino
    try:
        await fastino_service.ingest_trade(trade)
    except Exception as e:
        print(f"Fastino ingestion failed: {e}")

    return {
        "trade": trade,
        "status": "executed",
        "message": f"{'Bought' if trade_type == TradeType.BUY else 'Sold'} {quantity} shares of {symbol} at ${price}"
    }


@router.get("/user/behavior")
async def get_user_behavior():
    """Get learned user trading behavior from Fastino."""
    try:
        user_edge = await fastino_service.get_user_edge()
        risk_tolerance = await fastino_service.get_risk_tolerance()

        user_trades = list(trades_db.values())
        override_trades = [t for t in user_trades if t.source == TradeSource.USER_OVERRIDE]
        override_rate = len(override_trades) / len(user_trades) if user_trades else 0

        return {
            "total_trades": len(user_trades),
            "override_rate": override_rate,
            "risk_tolerance": risk_tolerance,
            "learned_edge": user_edge
        }
    except Exception as e:
        return {
            "total_trades": len(trades_db),
            "override_rate": 0,
            "risk_tolerance": 0.5,
            "learned_edge": None,
            "error": str(e)
        }


@router.post("/user/register")
async def register_user():
    """Register user in Fastino for behavioral learning."""
    try:
        result = await fastino_service.register_user()
        return {
            "status": "success",
            "message": "User registered in Fastino",
            "result": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to register user: {str(e)}")

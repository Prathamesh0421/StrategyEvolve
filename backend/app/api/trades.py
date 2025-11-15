from fastapi import APIRouter, HTTPException, Depends
from typing import List
from datetime import datetime
from sqlalchemy.orm import Session
import uuid
from app.models.trade import Trade, TradeType, TradeSource
from app.models.db_models import TradeDB
from app.core.database import get_db
from app.services.fastino_service import FastinoService

router = APIRouter()

fastino_service = FastinoService()


@router.get("/", response_model=List[Trade])
async def get_trades(db: Session = Depends(get_db)):
    """Get all trades from database."""
    db_trades = db.query(TradeDB).order_by(TradeDB.timestamp.desc()).all()
    
    # Convert DB models to Pydantic models
    trades = []
    for db_trade in db_trades:
        trade = Trade(
            id=db_trade.id,
            symbol=db_trade.symbol,
            trade_type=TradeType(db_trade.trade_type),
            quantity=db_trade.quantity,
            price=db_trade.price,
            timestamp=db_trade.timestamp,
            source=TradeSource(db_trade.source),
            strategy_id=db_trade.strategy_id,
            user_reasoning=db_trade.user_reasoning,
            pnl=db_trade.pnl,
            pnl_percentage=db_trade.pnl_percentage
        )
        trades.append(trade)
    
    return trades


@router.get("/{trade_id}", response_model=Trade)
async def get_trade(trade_id: str, db: Session = Depends(get_db)):
    """Get a specific trade."""
    db_trade = db.query(TradeDB).filter(TradeDB.id == trade_id).first()
    if not db_trade:
        raise HTTPException(status_code=404, detail="Trade not found")
    
    return Trade(
        id=db_trade.id,
        symbol=db_trade.symbol,
        trade_type=TradeType(db_trade.trade_type),
        quantity=db_trade.quantity,
        price=db_trade.price,
        timestamp=db_trade.timestamp,
        source=TradeSource(db_trade.source),
        strategy_id=db_trade.strategy_id,
        user_reasoning=db_trade.user_reasoning,
        pnl=db_trade.pnl,
        pnl_percentage=db_trade.pnl_percentage
    )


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
async def get_user_behavior(db: Session = Depends(get_db)):
    """Get learned user trading behavior from Fastino."""
    try:
        user_edge = await fastino_service.get_user_edge()
        risk_tolerance = await fastino_service.get_risk_tolerance()

        db_trades = db.query(TradeDB).all()
        override_trades = [t for t in db_trades if t.source == "user_override"]
        override_rate = len(override_trades) / len(db_trades) if db_trades else 0

        return {
            "total_trades": len(db_trades),
            "override_rate": override_rate,
            "risk_tolerance": risk_tolerance,
            "learned_edge": user_edge,
            "preferred_holding_period": 0,
            "emotional_patterns": {}
        }
    except Exception as e:
        db_trades = db.query(TradeDB).all()
        return {
            "total_trades": len(db_trades),
            "override_rate": 0,
            "risk_tolerance": 0.5,
            "learned_edge": None,
            "preferred_holding_period": 0,
            "emotional_patterns": {}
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

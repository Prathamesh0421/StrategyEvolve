from fastapi import APIRouter, HTTPException, Depends
from typing import List
from sqlalchemy.orm import Session
from app.models.strategy import Strategy, StrategyParams
from app.models.db_models import StrategyDB
from app.core.database import get_db
from app.services.backtest_service import BacktestService
from app.services.evolution_service import EvolutionService

router = APIRouter()

backtest_service = BacktestService()
evolution_service = EvolutionService()


@router.get("/", response_model=List[Strategy])
async def get_strategies(db: Session = Depends(get_db)):
    """Get all strategies from database."""
    db_strategies = db.query(StrategyDB).all()
    
    # Convert DB models to Pydantic models
    strategies = []
    for db_strat in db_strategies:
        strategy = Strategy(
            id=db_strat.id,
            name=db_strat.name,
            description=db_strat.description,
            params=StrategyParams(**db_strat.params),
            metrics=db_strat.metrics,
            generation=db_strat.generation,
            parent_id=db_strat.parent_id,
            created_at=db_strat.created_at,
            is_active=db_strat.is_active
        )
        strategies.append(strategy)
    
    return strategies


@router.get("/{strategy_id}", response_model=Strategy)
async def get_strategy(strategy_id: str, db: Session = Depends(get_db)):
    """Get a specific strategy by ID."""
    db_strat = db.query(StrategyDB).filter(StrategyDB.id == strategy_id).first()
    if not db_strat:
        raise HTTPException(status_code=404, detail="Strategy not found")
    
    return Strategy(
        id=db_strat.id,
        name=db_strat.name,
        description=db_strat.description,
        params=StrategyParams(**db_strat.params),
        metrics=db_strat.metrics,
        generation=db_strat.generation,
        parent_id=db_strat.parent_id,
        created_at=db_strat.created_at,
        is_active=db_strat.is_active
    )


@router.post("/", response_model=Strategy)
async def create_strategy(params: StrategyParams):
    """Create a new strategy and run backtest."""
    strategy = evolution_service.generate_initial_strategy()
    strategy.params = params

    # Run backtest
    _, metrics = backtest_service.run_backtest(params)
    strategy.metrics = metrics

    strategies_db[strategy.id] = strategy
    return strategy


@router.post("/initialize", response_model=Strategy)
async def initialize_base_strategy():
    """Initialize the base strategy for evolution."""
    strategy = evolution_service.generate_initial_strategy()
    strategies_db[strategy.id] = strategy
    return strategy


@router.post("/{strategy_id}/backtest", response_model=Strategy)
async def run_backtest(strategy_id: str):
    """Run backtest for a strategy."""
    if strategy_id not in strategies_db:
        raise HTTPException(status_code=404, detail="Strategy not found")

    strategy = strategies_db[strategy_id]
    _, metrics = backtest_service.run_backtest(strategy.params)
    strategy.metrics = metrics
    strategies_db[strategy_id] = strategy

    return strategy


@router.get("/active/current", response_model=Strategy)
async def get_active_strategy(db: Session = Depends(get_db)):
    """Get the currently active strategy."""
    db_strat = db.query(StrategyDB).filter(StrategyDB.is_active == True).first()
    if not db_strat:
        raise HTTPException(status_code=404, detail="No active strategy found")
    
    return Strategy(
        id=db_strat.id,
        name=db_strat.name,
        description=db_strat.description,
        params=StrategyParams(**db_strat.params),
        metrics=db_strat.metrics,
        generation=db_strat.generation,
        parent_id=db_strat.parent_id,
        created_at=db_strat.created_at,
        is_active=db_strat.is_active
    )


@router.post("/{strategy_id}/activate", response_model=Strategy)
async def activate_strategy(strategy_id: str, db: Session = Depends(get_db)):
    """Set a strategy as active and deactivate others."""
    db_strat = db.query(StrategyDB).filter(StrategyDB.id == strategy_id).first()
    if not db_strat:
        raise HTTPException(status_code=404, detail="Strategy not found")

    # Deactivate all strategies
    db.query(StrategyDB).update({"is_active": False})
    
    # Activate target strategy
    db_strat.is_active = True
    db.commit()
    db.refresh(db_strat)

    return Strategy(
        id=db_strat.id,
        name=db_strat.name,
        description=db_strat.description,
        params=StrategyParams(**db_strat.params),
        metrics=db_strat.metrics,
        generation=db_strat.generation,
        parent_id=db_strat.parent_id,
        created_at=db_strat.created_at,
        is_active=db_strat.is_active
    )

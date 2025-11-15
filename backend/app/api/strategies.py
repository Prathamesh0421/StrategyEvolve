from fastapi import APIRouter, HTTPException
from typing import List
from app.models.strategy import Strategy, StrategyParams
from app.services.backtest_service import BacktestService
from app.services.evolution_service import EvolutionService

router = APIRouter()

# In-memory storage for demo
strategies_db = {}
backtest_service = BacktestService()
evolution_service = EvolutionService()


@router.get("/", response_model=List[Strategy])
async def get_strategies():
    """Get all strategies."""
    return list(strategies_db.values())


@router.get("/{strategy_id}", response_model=Strategy)
async def get_strategy(strategy_id: str):
    """Get a specific strategy by ID."""
    if strategy_id not in strategies_db:
        raise HTTPException(status_code=404, detail="Strategy not found")
    return strategies_db[strategy_id]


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
async def get_active_strategy():
    """Get the currently active strategy."""
    active = [s for s in strategies_db.values() if s.is_active]
    if not active:
        raise HTTPException(status_code=404, detail="No active strategy found")
    return active[0]


@router.post("/{strategy_id}/activate", response_model=Strategy)
async def activate_strategy(strategy_id: str):
    """Set a strategy as active and deactivate others."""
    if strategy_id not in strategies_db:
        raise HTTPException(status_code=404, detail="Strategy not found")

    # Deactivate all strategies
    for s in strategies_db.values():
        s.is_active = False

    # Activate target strategy
    strategies_db[strategy_id].is_active = True

    return strategies_db[strategy_id]

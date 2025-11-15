from fastapi import APIRouter, HTTPException
from typing import List
from pydantic import BaseModel
import uuid
from app.models.strategy import Strategy, StrategyEvolution
from app.services.evolution_service import EvolutionService
from app.services.fastino_service import FastinoService
from app.services.evolution_logger import get_evolution_logger
from app.api.strategies import strategies_db

router = APIRouter()

evolution_service = EvolutionService()
fastino_service = FastinoService()
evolution_logger = get_evolution_logger()

# In-memory storage
evolution_history = []


class EvolveRequest(BaseModel):
    strategy_id: str
    num_variants: int = 10
    num_generations: int = 3


class PersonalizeRequest(BaseModel):
    strategy_id: str
    risk_tolerance: float = 0.5
    learned_patterns: dict = {}


@router.post("/evolve", response_model=dict)
async def evolve_strategy(request: EvolveRequest):
    """Run quantitative evolution on a strategy.

    Generates variants, backtests them, and selects the best.
    """
    if request.strategy_id not in strategies_db:
        raise HTTPException(status_code=404, detail="Strategy not found")

    parent_strategy = strategies_db[request.strategy_id]

    # Run evolution cycle
    best_strategy, history = evolution_service.run_evolution_cycle(
        parent_strategy,
        num_generations=request.num_generations,
        population_size=request.num_variants
    )

    # Store best strategy
    strategies_db[best_strategy.id] = best_strategy
    evolution_history.extend(history)

    # Calculate overall improvement
    if parent_strategy.metrics and best_strategy.metrics:
        improvement = {
            "sharpe_ratio": best_strategy.metrics.sharpe_ratio - parent_strategy.metrics.sharpe_ratio,
            "total_return": best_strategy.metrics.total_return - parent_strategy.metrics.total_return,
            "win_rate": best_strategy.metrics.win_rate - parent_strategy.metrics.win_rate
        }
    else:
        improvement = {}

    return {
        "parent_strategy": parent_strategy,
        "evolved_strategy": best_strategy,
        "improvement": improvement,
        "generations": request.num_generations,
        "history": history
    }


@router.post("/personalize", response_model=Strategy)
async def personalize_strategy(request: PersonalizeRequest):
    """Adjust strategy based on learned user behavior.

    Uses Fastino insights to personalize the strategy.
    """
    if request.strategy_id not in strategies_db:
        raise HTTPException(status_code=404, detail="Strategy not found")

    base_strategy = strategies_db[request.strategy_id]

    # Get user preferences from Fastino
    try:
        risk_tolerance = await fastino_service.get_risk_tolerance()
    except Exception:
        risk_tolerance = request.risk_tolerance

    # Incorporate user preferences
    personalized_strategy = evolution_service.incorporate_user_preferences(
        base_strategy,
        risk_tolerance,
        request.learned_patterns
    )

    # Store personalized strategy
    strategies_db[personalized_strategy.id] = personalized_strategy

    return personalized_strategy


@router.get("/history", response_model=List[StrategyEvolution])
async def get_evolution_history():
    """Get the complete evolution history."""
    return evolution_history


@router.get("/metrics/comparison")
async def compare_metrics():
    """Compare metrics across all strategy generations."""
    if not strategies_db:
        return {"strategies": []}

    strategies_list = sorted(
        strategies_db.values(),
        key=lambda s: s.generation
    )

    comparison = []
    for strategy in strategies_list:
        if strategy.metrics:
            comparison.append({
                "id": strategy.id,
                "name": strategy.name,
                "generation": strategy.generation,
                "sharpe_ratio": strategy.metrics.sharpe_ratio,
                "total_return": strategy.metrics.total_return,
                "win_rate": strategy.metrics.win_rate,
                "max_drawdown": strategy.metrics.max_drawdown
            })

    return {"strategies": comparison}


@router.post("/trigger-full-evolution")
async def trigger_full_evolution():
    """Trigger a full evolution cycle combining all three loops.

    1. Quantitative optimization
    2. Behavioral learning integration
    3. Market context integration
    """
    # Start logging this evolution run
    run_id = str(uuid.uuid4())[:8]

    # Get or create base strategy
    active_strategies = [s for s in strategies_db.values() if s.is_active]
    if not active_strategies:
        base_strategy = evolution_service.generate_initial_strategy()
        strategies_db[base_strategy.id] = base_strategy
    else:
        base_strategy = active_strategies[0]

    # Start evolution log
    evolution_logger.start_evolution_run(
        run_id=run_id,
        evolution_type="full",
        base_strategy_id=base_strategy.id,
        base_metrics=base_strategy.metrics.model_dump() if base_strategy.metrics else {}
    )

    # Loop 1: Quantitative Evolution
    evolved_strategy, quant_history = evolution_service.run_evolution_cycle(
        base_strategy,
        num_generations=2,
        population_size=8
    )
    strategies_db[evolved_strategy.id] = evolved_strategy

    # Loop 2: Behavioral Learning
    try:
        risk_tolerance = await fastino_service.get_risk_tolerance()
        user_edge = await fastino_service.get_user_edge()

        personalized_strategy = evolution_service.incorporate_user_preferences(
            evolved_strategy,
            risk_tolerance,
            {"user_edge": user_edge}
        )
        strategies_db[personalized_strategy.id] = personalized_strategy
        final_strategy = personalized_strategy
    except Exception as e:
        # If Fastino fails, continue with evolved strategy
        print(f"Fastino integration failed: {e}")
        final_strategy = evolved_strategy

    # Activate final strategy
    for s in strategies_db.values():
        s.is_active = False
    final_strategy.is_active = True

    # Complete evolution log
    evolution_logger.complete_evolution_run(
        final_strategy_id=final_strategy.id,
        final_metrics=final_strategy.metrics.model_dump() if final_strategy.metrics else {}
    )

    return {
        "base_strategy": base_strategy,
        "quantitative_evolution": evolved_strategy,
        "final_strategy": final_strategy,
        "evolution_history": quant_history,
        "run_id": run_id
    }

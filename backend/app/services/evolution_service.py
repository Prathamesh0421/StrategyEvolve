import uuid
import random
from typing import List, Tuple
from datetime import datetime
from app.models.strategy import Strategy, StrategyParams, StrategyEvolution
from app.services.backtest_service import BacktestService


class EvolutionService:
    """Strategy evolution and optimization service."""

    def __init__(self):
        self.backtest_service = BacktestService()
        self.population_size = 10
        self.mutation_rate = 0.2

    def generate_initial_strategy(self) -> Strategy:
        """Generate the base strategy to evolve from."""
        params = StrategyParams(
            short_window=10,
            long_window=50,
            stop_loss=0.02,
            take_profit=0.05,
            position_size=0.1
        )

        strategy = Strategy(
            id=str(uuid.uuid4()),
            name="MA Crossover Base",
            description="Moving Average Crossover strategy - base version",
            params=params,
            generation=0,
            is_active=True
        )

        # Run initial backtest
        _, metrics = self.backtest_service.run_backtest(params)
        strategy.metrics = metrics

        return strategy

    def mutate_params(self, params: StrategyParams) -> StrategyParams:
        """Mutate strategy parameters for evolution."""
        new_params = params.model_copy()

        # Randomly mutate parameters
        if random.random() < self.mutation_rate:
            new_params.short_window = max(5, params.short_window + random.randint(-5, 5))

        if random.random() < self.mutation_rate:
            new_params.long_window = max(20, params.long_window + random.randint(-10, 10))

        if random.random() < self.mutation_rate:
            new_params.stop_loss = max(0.01, min(0.1, params.stop_loss + random.uniform(-0.01, 0.01)))

        if random.random() < self.mutation_rate:
            new_params.take_profit = max(0.02, min(0.15, params.take_profit + random.uniform(-0.02, 0.02)))

        if random.random() < self.mutation_rate:
            new_params.position_size = max(0.05, min(0.3, params.position_size + random.uniform(-0.05, 0.05)))

        return new_params

    def crossover_params(self, parent1: StrategyParams, parent2: StrategyParams) -> StrategyParams:
        """Combine parameters from two parent strategies."""
        return StrategyParams(
            short_window=random.choice([parent1.short_window, parent2.short_window]),
            long_window=random.choice([parent1.long_window, parent2.long_window]),
            stop_loss=random.choice([parent1.stop_loss, parent2.stop_loss]),
            take_profit=random.choice([parent1.take_profit, parent2.take_profit]),
            position_size=random.choice([parent1.position_size, parent2.position_size])
        )

    def evolve_strategy(
        self,
        parent: Strategy,
        num_variants: int = 10
    ) -> List[Strategy]:
        """Evolve a strategy by generating and testing variants.

        Returns list of variant strategies sorted by performance.
        """
        variants = []

        for i in range(num_variants):
            # Mutate parent parameters
            new_params = self.mutate_params(parent.params)

            # Create new strategy
            variant = Strategy(
                id=str(uuid.uuid4()),
                name=f"{parent.name} - Gen{parent.generation + 1} Variant{i + 1}",
                description=f"Evolved variant {i + 1} from {parent.name}",
                params=new_params,
                generation=parent.generation + 1,
                parent_id=parent.id,
                created_at=datetime.now()
            )

            # Run backtest
            _, metrics = self.backtest_service.run_backtest(new_params)
            variant.metrics = metrics

            variants.append(variant)

        # Sort by Sharpe ratio (primary metric)
        variants.sort(key=lambda s: s.metrics.sharpe_ratio, reverse=True)

        return variants

    def select_best_strategy(
        self,
        strategies: List[Strategy],
        weights: dict = None
    ) -> Strategy:
        """Select best strategy based on multiple metrics.

        Args:
            strategies: List of strategies to evaluate
            weights: Dictionary of metric weights for scoring
        """
        if weights is None:
            weights = {
                "sharpe_ratio": 0.4,
                "total_return": 0.3,
                "win_rate": 0.2,
                "max_drawdown": 0.1  # Negative impact
            }

        best_strategy = None
        best_score = float("-inf")

        for strategy in strategies:
            if not strategy.metrics:
                continue

            # Calculate weighted score
            score = (
                strategy.metrics.sharpe_ratio * weights["sharpe_ratio"] +
                strategy.metrics.total_return * 100 * weights["total_return"] +
                strategy.metrics.win_rate * 100 * weights["win_rate"] -
                strategy.metrics.max_drawdown * 100 * weights["max_drawdown"]
            )

            if score > best_score:
                best_score = score
                best_strategy = strategy

        return best_strategy

    def run_evolution_cycle(
        self,
        current_strategy: Strategy,
        num_generations: int = 3,
        population_size: int = 10
    ) -> Tuple[Strategy, List[StrategyEvolution]]:
        """Run multiple generations of evolution.

        Returns the best evolved strategy and evolution history.
        """
        evolution_history = []
        current = current_strategy

        for gen in range(num_generations):
            # Generate variants
            variants = self.evolve_strategy(current, population_size)

            # Select best variant
            best_variant = self.select_best_strategy(variants)

            # Calculate improvement
            if current.metrics and best_variant.metrics:
                improvement = (
                    (best_variant.metrics.sharpe_ratio - current.metrics.sharpe_ratio) /
                    abs(current.metrics.sharpe_ratio)
                    if current.metrics.sharpe_ratio != 0 else 0
                )
            else:
                improvement = 0.0

            # Record evolution
            evolution_history.append(StrategyEvolution(
                strategy_id=best_variant.id,
                generation=best_variant.generation,
                metrics=best_variant.metrics,
                timestamp=datetime.now(),
                improvement=improvement
            ))

            # Update current strategy for next generation
            current = best_variant

        return current, evolution_history

    def incorporate_user_preferences(
        self,
        strategy: Strategy,
        risk_tolerance: float,
        learned_patterns: dict
    ) -> Strategy:
        """Adjust strategy based on learned user preferences.

        Args:
            strategy: Base strategy to adjust
            risk_tolerance: User's risk tolerance (0-1)
            learned_patterns: Patterns discovered by Fastino
        """
        adjusted_params = strategy.params.model_copy()

        # Adjust position size based on risk tolerance
        adjusted_params.position_size = 0.05 + (risk_tolerance * 0.2)

        # Adjust stop loss based on risk tolerance
        # Lower risk tolerance = tighter stop loss
        adjusted_params.stop_loss = 0.01 + ((1 - risk_tolerance) * 0.05)

        # Adjust take profit based on patterns
        # If user tends to take profits early, reduce take_profit target
        if learned_patterns.get("prefers_quick_profits", False):
            adjusted_params.take_profit *= 0.8

        # Create adjusted strategy
        adjusted_strategy = Strategy(
            id=str(uuid.uuid4()),
            name=f"{strategy.name} - Personalized",
            description="Strategy adjusted for user preferences",
            params=adjusted_params,
            generation=strategy.generation,
            parent_id=strategy.id,
            created_at=datetime.now()
        )

        # Run backtest with adjusted parameters
        _, metrics = self.backtest_service.run_backtest(adjusted_params)
        adjusted_strategy.metrics = metrics

        return adjusted_strategy

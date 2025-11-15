# Strategy Generation & Evolution - Deep Dive

## 📚 Table of Contents
1. [How Strategies Are Generated](#how-strategies-are-generated)
2. [The Base Strategy](#the-base-strategy)
3. [Strategy Parameters Explained](#strategy-parameters-explained)
4. [The Evolution Process](#the-evolution-process)
5. [Code Walkthrough](#code-walkthrough)
6. [Example Evolution](#example-evolution)

---

## How Strategies Are Generated

Strategies in StrategyEvolve are created through a **genetic algorithm** inspired by biological evolution. Here's the complete process:

### **Generation Flow**

```
┌─────────────────────────────────────────────────────────────┐
│                  STRATEGY GENERATION FLOW                    │
└─────────────────────────────────────────────────────────────┘

Step 1: BASE STRATEGY INITIALIZATION
    ↓
User clicks "Initialize Base Strategy"
    ↓
┌──────────────────────────────────────────┐
│ Backend: generate_initial_strategy()    │
│ File: evolution_service.py:26           │
│                                          │
│ Creates:                                 │
│   ID: unique UUID                        │
│   Name: "MA Crossover Base"             │
│   Generation: 0 (parent)                │
│   Parameters:                            │
│     - short_window = 10                  │
│     - long_window = 50                   │
│     - stop_loss = 0.02 (2%)             │
│     - take_profit = 0.05 (5%)           │
│     - position_size = 0.1 (10%)         │
└──────────────────────────────────────────┘
    ↓
Step 2: BACKTEST BASE STRATEGY
    ↓
┌──────────────────────────────────────────┐
│ Backend: run_backtest()                  │
│ File: backtest_service.py:92             │
│                                          │
│ Process:                                 │
│ 1. Generate synthetic market data        │
│    - 365 days of OHLCV data             │
│    - Geometric Brownian motion          │
│    - Realistic price movements          │
│                                          │
│ 2. Simulate trading strategy            │
│    - Buy when short MA > long MA        │
│    - Sell when short MA < long MA       │
│    - Apply stop loss & take profit      │
│    - Track all trades                   │
│                                          │
│ 3. Calculate metrics                    │
│    - Total Return                       │
│    - Sharpe Ratio                       │
│    - Max Drawdown                       │
│    - Win Rate                           │
│    - Number of Trades                   │
└──────────────────────────────────────────┘
    ↓
Step 3: STORE BASE STRATEGY WITH METRICS
    ↓
Strategy stored in strategies_db
    ↓
Returned to frontend for display


Step 4: EVOLUTION (User triggers)
    ↓
┌──────────────────────────────────────────┐
│ Backend: evolve_strategy()               │
│ File: evolution_service.py:67            │
│                                          │
│ For each generation (default: 3):       │
│                                          │
│   Generate Variants (10 variants):      │
│   ├─> Variant 1: Mutate parameters      │
│   ├─> Variant 2: Mutate parameters      │
│   ├─> Variant 3: Mutate parameters      │
│   └─> ... (7 more variants)             │
│                                          │
│   Backtest Each Variant:                │
│   ├─> Run 365 days simulation           │
│   ├─> Calculate metrics                 │
│   └─> Store results                     │
│                                          │
│   Select Best Variant:                  │
│   ├─> Sort by Sharpe ratio              │
│   ├─> Apply weighted scoring            │
│   └─> Choose winner                     │
│                                          │
│   Use winner as parent for next gen     │
└──────────────────────────────────────────┘
    ↓
Best strategy across all generations returned
```

---

## The Base Strategy

### **What Is It?**

The base strategy is a **Moving Average (MA) Crossover** strategy - one of the most well-known and tested trading strategies.

### **How It Works**

```python
# Simplified logic from backtest_service.py

# Calculate two moving averages
short_ma = prices.rolling(window=10).mean()  # Fast-moving
long_ma = prices.rolling(window=50).mean()   # Slow-moving

# Trading signals
if short_ma > long_ma:
    # Bullish signal - BUY
    # Market momentum is upward

elif short_ma < long_ma:
    # Bearish signal - SELL
    # Market momentum is downward
```

### **Visual Example**

```
Price Chart with Moving Averages:

   160 ┤                            ╱╲    ╱╲
   155 ┤                       ╱╲  ╱  ╲  ╱  ╲
   150 ┤    ╱╲            ╱╲  ╱  ╲╱    ╲╱    ╲─── Short MA (10-day)
   145 ┤   ╱  ╲      ╱╲  ╱  ╲╱
   140 ┤  ╱    ╲    ╱  ╲╱                      ─── Long MA (50-day)
   135 ┤ ╱      ╲  ╱
   130 ┤╱        ╲╱                            ─── Price

        │    │    │    │    │
        BUY       SELL BUY  SELL

When short MA crosses ABOVE long MA → BUY signal
When short MA crosses BELOW long MA → SELL signal
```

---

## Strategy Parameters Explained

Each strategy has **5 key parameters** that control its behavior:

### **1. Short Window** (`short_window`)

```python
Default: 10 days
Range: 5-20 days
```

**What it does:**
- Controls the short-term moving average period
- Smaller = More responsive to price changes (more trades)
- Larger = Smoother, fewer false signals (fewer trades)

**Example:**
- `short_window=5`: Very sensitive, catches quick moves, more whipsaws
- `short_window=15`: More stable, fewer trades

### **2. Long Window** (`long_window`)

```python
Default: 50 days
Range: 20-100 days
```

**What it does:**
- Controls the long-term moving average period
- The "trend" indicator
- Should always be larger than short_window

**Example:**
- `long_window=30`: Faster trend detection
- `long_window=80`: Captures longer-term trends only

### **3. Stop Loss** (`stop_loss`)

```python
Default: 0.02 (2%)
Range: 0.01-0.10 (1%-10%)
```

**What it does:**
- Maximum loss allowed before exiting a trade
- Risk management parameter
- If price drops X% below entry, SELL immediately

**Example:**
```python
Entry price: $150
stop_loss: 0.02 (2%)
Stop price: $150 * (1 - 0.02) = $147

If price drops to $147 → Auto-sell to limit loss
```

### **4. Take Profit** (`take_profit`)

```python
Default: 0.05 (5%)
Range: 0.02-0.15 (2%-15%)
```

**What it does:**
- Target profit before exiting a trade
- If price rises X% above entry, SELL to lock in gains

**Example:**
```python
Entry price: $150
take_profit: 0.05 (5%)
Target price: $150 * (1 + 0.05) = $157.50

If price rises to $157.50 → Auto-sell to secure profit
```

### **5. Position Size** (`position_size`)

```python
Default: 0.1 (10% of capital)
Range: 0.05-0.30 (5%-30%)
```

**What it does:**
- Percentage of total capital to use per trade
- Risk/reward control
- Smaller = Conservative, Larger = Aggressive

**Example:**
```python
Total capital: $100,000
position_size: 0.1 (10%)
Trade size: $10,000

If stock is $150/share → Buy 66 shares
```

---

## The Evolution Process

### **Mutation - How Parameters Change**

From `evolution_service.py:44-61`:

```python
def mutate_params(self, params: StrategyParams) -> StrategyParams:
    """Mutate strategy parameters for evolution."""
    new_params = params.model_copy()

    mutation_rate = 0.2  # 20% chance each parameter mutates

    # Mutate short_window
    if random.random() < mutation_rate:
        # Add or subtract 1-5 days, minimum 5
        new_params.short_window = max(5,
            params.short_window + random.randint(-5, 5))

    # Mutate long_window
    if random.random() < mutation_rate:
        # Add or subtract 5-10 days, minimum 20
        new_params.long_window = max(20,
            params.long_window + random.randint(-10, 10))

    # Mutate stop_loss
    if random.random() < mutation_rate:
        # Adjust by ±0.01, keep in range [0.01, 0.1]
        new_params.stop_loss = max(0.01, min(0.1,
            params.stop_loss + random.uniform(-0.01, 0.01)))

    # Mutate take_profit
    if random.random() < mutation_rate:
        # Adjust by ±0.02, keep in range [0.02, 0.15]
        new_params.take_profit = max(0.02, min(0.15,
            params.take_profit + random.uniform(-0.02, 0.02)))

    # Mutate position_size
    if random.random() < mutation_rate:
        # Adjust by ±0.05, keep in range [0.05, 0.3]
        new_params.position_size = max(0.05, min(0.3,
            params.position_size + random.uniform(-0.05, 0.05)))

    return new_params
```

### **Selection - How Best Strategy Is Chosen**

From `evolution_service.py:86-109`:

```python
def select_best_strategy(self, strategies: List[Strategy]) -> Strategy:
    """Select best strategy based on multiple metrics."""

    # Weights for scoring
    weights = {
        "sharpe_ratio": 0.4,    # 40% weight - risk-adjusted returns
        "total_return": 0.3,    # 30% weight - raw performance
        "win_rate": 0.2,        # 20% weight - consistency
        "max_drawdown": 0.1     # 10% weight - risk (negative)
    }

    best_strategy = None
    best_score = float("-inf")

    for strategy in strategies:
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
```

**Scoring Example:**

```
Strategy A:
  Sharpe Ratio: 1.5    →  1.5 × 0.4 = 0.60
  Total Return: 0.18   → 18.0 × 0.3 = 5.40
  Win Rate: 0.52       → 52.0 × 0.2 = 10.4
  Max Drawdown: 0.08   → -8.0 × 0.1 = -0.80
  ────────────────────────────────────────
  Total Score: 15.60

Strategy B:
  Sharpe Ratio: 1.8    →  1.8 × 0.4 = 0.72
  Total Return: 0.15   → 15.0 × 0.3 = 4.50
  Win Rate: 0.48       → 48.0 × 0.2 = 9.60
  Max Drawdown: 0.05   → -5.0 × 0.1 = -0.50
  ────────────────────────────────────────
  Total Score: 14.32

Winner: Strategy A (higher total score)
```

---

## Code Walkthrough

### **File 1: `evolution_service.py`**

**Location:** `backend/app/services/evolution_service.py`

```python
class EvolutionService:
    """Strategy evolution and optimization service."""

    def __init__(self):
        self.backtest_service = BacktestService()
        self.population_size = 10  # Number of variants per generation
        self.mutation_rate = 0.2   # 20% chance to mutate each param

    # 1. GENERATE BASE STRATEGY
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

    # 2. MUTATE PARAMETERS
    def mutate_params(self, params: StrategyParams) -> StrategyParams:
        """Mutate strategy parameters for evolution."""
        # See mutation code above
        ...

    # 3. EVOLVE STRATEGY
    def evolve_strategy(
        self,
        parent: Strategy,
        num_variants: int = 10
    ) -> List[Strategy]:
        """Evolve a strategy by generating and testing variants."""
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

        # Sort by Sharpe ratio
        variants.sort(key=lambda s: s.metrics.sharpe_ratio, reverse=True)

        return variants

    # 4. RUN MULTIPLE GENERATIONS
    def run_evolution_cycle(
        self,
        current_strategy: Strategy,
        num_generations: int = 3,
        population_size: int = 10
    ) -> Tuple[Strategy, List[StrategyEvolution]]:
        """Run multiple generations of evolution."""
        evolution_history = []
        current = current_strategy

        for gen in range(num_generations):
            # Generate variants
            variants = self.evolve_strategy(current, population_size)

            # Select best variant
            best_variant = self.select_best_strategy(variants)

            # Calculate improvement
            improvement = (
                (best_variant.metrics.sharpe_ratio -
                 current.metrics.sharpe_ratio) /
                abs(current.metrics.sharpe_ratio)
            )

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
```

### **File 2: `backtest_service.py`**

**Location:** `backend/app/services/backtest_service.py`

Key method: `simulate_strategy()` (lines 92-207)

```python
def simulate_strategy(
    self,
    data: List[MarketData],
    params: StrategyParams,
    initial_capital: float = 100000.0
) -> Tuple[List[dict], BacktestMetrics]:
    """Simulate trading strategy and calculate performance metrics."""

    # Calculate moving averages
    df = self.calculate_indicators(
        data,
        params.short_window,
        params.long_window
    )

    cash = initial_capital
    position = 0.0  # Shares held
    position_price = 0.0  # Entry price
    trades = []
    equity_curve = []

    for i in range(len(df)):
        row = df.iloc[i]
        current_price = row["close"]
        portfolio_value = cash + (position * current_price)
        equity_curve.append(portfolio_value)

        # BUYING LOGIC
        if position == 0:  # No position
            if row["short_ma"] > row["long_ma"]:
                # BUY SIGNAL
                position_value = portfolio_value * params.position_size
                position = position_value / current_price
                position_price = current_price
                cash -= position_value

                trades.append({
                    "timestamp": row["timestamp"],
                    "type": "buy",
                    "price": current_price,
                    "quantity": position
                })

        # SELLING LOGIC
        else:  # Have position
            # Stop loss check
            if current_price <= position_price * (1 - params.stop_loss):
                # SELL at stop loss
                sell_value = position * current_price
                cash += sell_value
                pnl = sell_value - (position * position_price)

                trades.append({
                    "type": "sell",
                    "price": current_price,
                    "pnl": pnl,
                    "reason": "stop_loss"
                })
                position = 0.0

            # Take profit check
            elif current_price >= position_price * (1 + params.take_profit):
                # SELL at take profit
                sell_value = position * current_price
                cash += sell_value
                pnl = sell_value - (position * position_price)

                trades.append({
                    "type": "sell",
                    "price": current_price,
                    "pnl": pnl,
                    "reason": "take_profit"
                })
                position = 0.0

            # Sell signal
            elif row["short_ma"] < row["long_ma"]:
                # SELL on signal
                sell_value = position * current_price
                cash += sell_value
                pnl = sell_value - (position * position_price)

                trades.append({
                    "type": "sell",
                    "price": current_price,
                    "pnl": pnl,
                    "reason": "signal"
                })
                position = 0.0

    # Calculate final metrics
    final_value = cash + (position * df.iloc[-1]["close"])
    total_return = (final_value - initial_capital) / initial_capital

    # Sharpe ratio
    returns = pd.Series(equity_curve).pct_change().dropna()
    sharpe_ratio = (returns.mean() / returns.std()) * np.sqrt(252)

    # Max drawdown
    equity_series = pd.Series(equity_curve)
    running_max = equity_series.expanding().max()
    drawdown = (equity_series - running_max) / running_max
    max_drawdown = abs(drawdown.min())

    # Win rate
    winning_trades = [t for t in trades if t.get("pnl", 0) > 0]
    total_trades = len([t for t in trades if "pnl" in t])
    win_rate = len(winning_trades) / total_trades if total_trades > 0 else 0.0

    metrics = BacktestMetrics(
        total_return=round(total_return, 4),
        sharpe_ratio=round(sharpe_ratio, 2),
        max_drawdown=round(max_drawdown, 4),
        win_rate=round(win_rate, 4),
        num_trades=total_trades,
        avg_trade_return=round(np.mean([t["pnl"] for t in trades if "pnl" in t]), 2)
    )

    return trades, metrics
```

---

## Example Evolution

### **Generation 0: Base Strategy**

```python
Base Strategy:
  short_window: 10
  long_window: 50
  stop_loss: 0.02
  take_profit: 0.05
  position_size: 0.1

Backtest Results:
  Sharpe Ratio: 1.23
  Total Return: 15.4%
  Win Rate: 45.2%
  Max Drawdown: 8.1%
```

### **Generation 1: Create 10 Variants**

```python
Variant 1 (Mutation: short_window, take_profit):
  short_window: 12  ← Changed
  long_window: 50
  stop_loss: 0.02
  take_profit: 0.07  ← Changed
  position_size: 0.1
  → Sharpe: 1.28 ✓

Variant 2 (Mutation: long_window):
  short_window: 10
  long_window: 45  ← Changed
  stop_loss: 0.02
  take_profit: 0.05
  position_size: 0.1
  → Sharpe: 1.19 ✗

Variant 3 (Mutation: position_size, stop_loss):
  short_window: 10
  long_window: 50
  stop_loss: 0.015  ← Changed
  take_profit: 0.05
  position_size: 0.15  ← Changed
  → Sharpe: 1.41 ✓✓ BEST!

... (7 more variants)

Best of Generation 1: Variant 3
  Sharpe: 1.41 (+14.6% improvement)
```

### **Generation 2: Evolve from Variant 3**

```python
Parent: Variant 3
  Sharpe: 1.41

Generate 10 new variants...

Best of Generation 2:
  short_window: 11
  long_window: 52
  stop_loss: 0.018
  take_profit: 0.06
  position_size: 0.14

  Sharpe: 1.58 (+12% improvement from parent)
  Total Return: 21.3%
  Win Rate: 51.8%
```

### **Generation 3: Final Evolution**

```python
Best of Generation 3:
  short_window: 13
  long_window: 48
  stop_loss: 0.019
  take_profit: 0.065
  position_size: 0.13

  Sharpe: 1.67 (+5.7% improvement)
  Total Return: 23.1%
  Win Rate: 53.4%

TOTAL IMPROVEMENT FROM BASE:
  Sharpe: 1.23 → 1.67 (+35.8%)
  Return: 15.4% → 23.1% (+50%)
  Win Rate: 45.2% → 53.4% (+18.1%)
```

---

## Summary

### **Key Takeaways**

1. **Base Strategy**: Simple MA Crossover with 5 parameters
2. **Mutation**: Random changes to parameters (20% chance each)
3. **Selection**: Best strategy chosen by weighted scoring
4. **Evolution**: Multi-generation improvement (typically 3 generations)
5. **Result**: 30-50% improvement in Sharpe ratio

### **Why It Works**

- **Genetic Algorithm**: Proven optimization technique
- **Multiple Metrics**: Not just returns, but risk-adjusted performance
- **Iterative**: Each generation builds on the best of the previous
- **Quantifiable**: Clear before/after metrics

### **Files to Reference**

- **Evolution Logic**: `backend/app/services/evolution_service.py`
- **Backtesting**: `backend/app/services/backtest_service.py`
- **API Endpoints**: `backend/app/api/strategies.py`, `backend/app/api/evolution.py`
- **Models**: `backend/app/models/strategy.py`

---

**Ready to evolve strategies? Check out the demo at http://localhost:5173!** 🚀

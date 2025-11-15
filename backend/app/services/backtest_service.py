import numpy as np
import pandas as pd
from typing import List, Tuple
from datetime import datetime, timedelta
from app.models.strategy import StrategyParams, BacktestMetrics
from app.models.market import MarketData


class BacktestService:
    """Backtesting engine with synthetic market data."""

    def __init__(self):
        self.data_cache = {}

    def generate_synthetic_data(
        self,
        symbol: str = "AAPL",
        days: int = 365,
        initial_price: float = 150.0,
        volatility: float = 0.02
    ) -> List[MarketData]:
        """Generate synthetic OHLCV data with realistic price movements."""

        # Use geometric Brownian motion for price simulation
        np.random.seed(42)  # For reproducibility

        timestamps = []
        prices = []
        current_price = initial_price
        start_date = datetime.now() - timedelta(days=days)

        for i in range(days):
            timestamp = start_date + timedelta(days=i)

            # Random daily return
            daily_return = np.random.normal(0.0005, volatility)
            current_price *= (1 + daily_return)

            # Generate OHLC with intraday volatility
            open_price = current_price * (1 + np.random.normal(0, 0.005))
            high_price = current_price * (1 + abs(np.random.normal(0.01, 0.01)))
            low_price = current_price * (1 - abs(np.random.normal(0.01, 0.01)))
            close_price = current_price
            volume = np.random.uniform(50_000_000, 150_000_000)

            timestamps.append(timestamp)
            prices.append(MarketData(
                timestamp=timestamp,
                open=round(open_price, 2),
                high=round(high_price, 2),
                low=round(low_price, 2),
                close=round(close_price, 2),
                volume=int(volume)
            ))

        return prices

    def calculate_indicators(
        self,
        data: List[MarketData],
        short_window: int,
        long_window: int
    ) -> pd.DataFrame:
        """Calculate technical indicators (moving averages)."""

        df = pd.DataFrame([
            {
                "timestamp": d.timestamp,
                "close": d.close,
                "volume": d.volume
            }
            for d in data
        ])

        df["short_ma"] = df["close"].rolling(window=short_window).mean()
        df["long_ma"] = df["close"].rolling(window=long_window).mean()

        return df

    def simulate_strategy(
        self,
        data: List[MarketData],
        params: StrategyParams,
        initial_capital: float = 100000.0
    ) -> Tuple[List[dict], BacktestMetrics]:
        """Simulate trading strategy and calculate performance metrics."""

        df = self.calculate_indicators(data, params.short_window, params.long_window)

        cash = initial_capital
        position = 0.0
        position_price = 0.0
        trades = []
        equity_curve = []

        for i in range(len(df)):
            row = df.iloc[i]

            if pd.isna(row["short_ma"]) or pd.isna(row["long_ma"]):
                equity_curve.append(cash)
                continue

            current_price = row["close"]
            portfolio_value = cash + (position * current_price)
            equity_curve.append(portfolio_value)

            # Moving Average Crossover Strategy
            if position == 0:  # No position
                # Buy signal: short MA crosses above long MA
                if row["short_ma"] > row["long_ma"]:
                    # Buy with position_size of capital
                    position_value = portfolio_value * params.position_size
                    position = position_value / current_price
                    position_price = current_price
                    cash -= position_value

                    trades.append({
                        "timestamp": row["timestamp"],
                        "type": "buy",
                        "price": current_price,
                        "quantity": position,
                        "value": position_value
                    })

            else:  # Have position
                # Stop loss check
                if current_price <= position_price * (1 - params.stop_loss):
                    # Sell at stop loss
                    sell_value = position * current_price
                    cash += sell_value
                    pnl = sell_value - (position * position_price)

                    trades.append({
                        "timestamp": row["timestamp"],
                        "type": "sell",
                        "price": current_price,
                        "quantity": position,
                        "value": sell_value,
                        "pnl": pnl,
                        "reason": "stop_loss"
                    })

                    position = 0.0
                    position_price = 0.0

                # Take profit check
                elif current_price >= position_price * (1 + params.take_profit):
                    # Sell at take profit
                    sell_value = position * current_price
                    cash += sell_value
                    pnl = sell_value - (position * position_price)

                    trades.append({
                        "timestamp": row["timestamp"],
                        "type": "sell",
                        "price": current_price,
                        "quantity": position,
                        "value": sell_value,
                        "pnl": pnl,
                        "reason": "take_profit"
                    })

                    position = 0.0
                    position_price = 0.0

                # Sell signal: short MA crosses below long MA
                elif row["short_ma"] < row["long_ma"]:
                    sell_value = position * current_price
                    cash += sell_value
                    pnl = sell_value - (position * position_price)

                    trades.append({
                        "timestamp": row["timestamp"],
                        "type": "sell",
                        "price": current_price,
                        "quantity": position,
                        "value": sell_value,
                        "pnl": pnl,
                        "reason": "signal"
                    })

                    position = 0.0
                    position_price = 0.0

        # Calculate final metrics
        final_value = cash + (position * df.iloc[-1]["close"])
        total_return = (final_value - initial_capital) / initial_capital

        # Calculate Sharpe ratio
        returns = pd.Series(equity_curve).pct_change().dropna()
        sharpe_ratio = (returns.mean() / returns.std()) * np.sqrt(252) if returns.std() > 0 else 0.0

        # Calculate max drawdown
        equity_series = pd.Series(equity_curve)
        running_max = equity_series.expanding().max()
        drawdown = (equity_series - running_max) / running_max
        max_drawdown = abs(drawdown.min())

        # Win rate
        winning_trades = [t for t in trades if t.get("pnl", 0) > 0]
        total_trades = len([t for t in trades if "pnl" in t])
        win_rate = len(winning_trades) / total_trades if total_trades > 0 else 0.0

        # Average trade return
        trade_pnls = [t["pnl"] for t in trades if "pnl" in t]
        avg_trade_return = np.mean(trade_pnls) if trade_pnls else 0.0

        metrics = BacktestMetrics(
            total_return=round(total_return, 4),
            sharpe_ratio=round(sharpe_ratio, 2),
            max_drawdown=round(max_drawdown, 4),
            win_rate=round(win_rate, 4),
            num_trades=total_trades,
            avg_trade_return=round(avg_trade_return, 2)
        )

        return trades, metrics

    def run_backtest(
        self,
        params: StrategyParams,
        symbol: str = "AAPL"
    ) -> Tuple[List[dict], BacktestMetrics]:
        """Run complete backtest with synthetic data."""

        # Generate or retrieve cached data
        if symbol not in self.data_cache:
            self.data_cache[symbol] = self.generate_synthetic_data(symbol)

        data = self.data_cache[symbol]
        trades, metrics = self.simulate_strategy(data, params)

        return trades, metrics

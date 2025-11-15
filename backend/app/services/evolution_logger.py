"""
Evolution Logger - Tracks data usage from Fastino and LinkUp during evolution.
"""
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict


@dataclass
class FastinoDataLog:
    """Log entry for Fastino API calls."""
    timestamp: str
    endpoint: str  # "register", "ingest", "query"
    query: Optional[str] = None
    stage: Optional[int] = None
    response_summary: Optional[str] = None
    success: bool = True
    error: Optional[str] = None


@dataclass
class LinkUpDataLog:
    """Log entry for LinkUp API calls."""
    timestamp: str
    endpoint: str  # "search"
    query: str
    num_results: int = 0
    sentiment_score: Optional[float] = None
    top_headlines: Optional[List[str]] = None
    success: bool = True
    error: Optional[str] = None


@dataclass
class EvolutionRunLog:
    """Complete log for one evolution run."""
    run_id: str
    started_at: str
    completed_at: Optional[str] = None
    evolution_type: str = "full"  # "quantitative", "behavioral", "full"

    # Data sources used
    used_synthetic_data: bool = True
    used_fastino: bool = False
    used_linkup: bool = False

    # Base strategy
    base_strategy_id: str = ""
    base_metrics: Optional[Dict[str, Any]] = None

    # Evolution results
    final_strategy_id: str = ""
    final_metrics: Optional[Dict[str, Any]] = None
    improvement_percentage: Optional[float] = None

    # Detailed API logs
    fastino_calls: List[Dict[str, Any]] = None
    linkup_calls: List[Dict[str, Any]] = None

    # Summary
    total_fastino_calls: int = 0
    total_linkup_calls: int = 0
    fastino_insights_used: List[str] = None
    linkup_insights_used: List[str] = None

    def __post_init__(self):
        if self.fastino_calls is None:
            self.fastino_calls = []
        if self.linkup_calls is None:
            self.linkup_calls = []
        if self.fastino_insights_used is None:
            self.fastino_insights_used = []
        if self.linkup_insights_used is None:
            self.linkup_insights_used = []


class EvolutionLogger:
    """Logger for tracking evolution runs and API usage."""

    def __init__(self):
        self.log_dir = Path("logs")
        self.log_dir.mkdir(exist_ok=True)
        self.current_run: Optional[EvolutionRunLog] = None

    def start_evolution_run(
        self,
        run_id: str,
        evolution_type: str,
        base_strategy_id: str,
        base_metrics: Dict[str, Any]
    ) -> EvolutionRunLog:
        """Start logging a new evolution run."""
        self.current_run = EvolutionRunLog(
            run_id=run_id,
            started_at=datetime.now().isoformat(),
            evolution_type=evolution_type,
            base_strategy_id=base_strategy_id,
            base_metrics=base_metrics
        )
        return self.current_run

    def log_fastino_call(
        self,
        endpoint: str,
        query: Optional[str] = None,
        stage: Optional[int] = None,
        response_summary: Optional[str] = None,
        success: bool = True,
        error: Optional[str] = None
    ):
        """Log a Fastino API call."""
        if not self.current_run:
            return

        log_entry = FastinoDataLog(
            timestamp=datetime.now().isoformat(),
            endpoint=endpoint,
            query=query,
            stage=stage,
            response_summary=response_summary,
            success=success,
            error=error
        )

        self.current_run.fastino_calls.append(asdict(log_entry))
        self.current_run.total_fastino_calls += 1
        self.current_run.used_fastino = True

        if response_summary:
            self.current_run.fastino_insights_used.append(response_summary)

    def log_linkup_call(
        self,
        endpoint: str,
        query: str,
        num_results: int = 0,
        sentiment_score: Optional[float] = None,
        top_headlines: Optional[List[str]] = None,
        success: bool = True,
        error: Optional[str] = None
    ):
        """Log a LinkUp API call."""
        if not self.current_run:
            return

        log_entry = LinkUpDataLog(
            timestamp=datetime.now().isoformat(),
            endpoint=endpoint,
            query=query,
            num_results=num_results,
            sentiment_score=sentiment_score,
            top_headlines=top_headlines,
            success=success,
            error=error
        )

        self.current_run.linkup_calls.append(asdict(log_entry))
        self.current_run.total_linkup_calls += 1
        self.current_run.used_linkup = True

        insight = f"Sentiment: {sentiment_score}, Articles: {num_results}"
        self.current_run.linkup_insights_used.append(insight)

    def complete_evolution_run(
        self,
        final_strategy_id: str,
        final_metrics: Dict[str, Any]
    ):
        """Complete the current evolution run and save log."""
        if not self.current_run:
            return

        self.current_run.completed_at = datetime.now().isoformat()
        self.current_run.final_strategy_id = final_strategy_id
        self.current_run.final_metrics = final_metrics

        # Calculate improvement
        if self.current_run.base_metrics and final_metrics:
            base_sharpe = self.current_run.base_metrics.get("sharpe_ratio", 0)
            final_sharpe = final_metrics.get("sharpe_ratio", 0)
            if base_sharpe > 0:
                improvement = ((final_sharpe - base_sharpe) / base_sharpe) * 100
                self.current_run.improvement_percentage = round(improvement, 2)

        # Save to file
        self._save_log()

        # Also create a summary file
        self._save_summary()

    def _save_log(self):
        """Save complete log to JSON file."""
        if not self.current_run:
            return

        filename = f"evolution_run_{self.current_run.run_id}.json"
        filepath = self.log_dir / filename

        with open(filepath, 'w') as f:
            json.dump(asdict(self.current_run), f, indent=2)

        print(f"📝 Evolution log saved: {filepath}")

    def _save_summary(self):
        """Save human-readable summary."""
        if not self.current_run:
            return

        filename = f"evolution_summary_{self.current_run.run_id}.txt"
        filepath = self.log_dir / filename

        run = self.current_run

        summary = f"""
╔══════════════════════════════════════════════════════════════════════╗
║                    EVOLUTION RUN SUMMARY                              ║
╚══════════════════════════════════════════════════════════════════════╝

Run ID: {run.run_id}
Type: {run.evolution_type}
Started: {run.started_at}
Completed: {run.completed_at}

═══════════════════════════════════════════════════════════════════════
DATA SOURCES USED
═══════════════════════════════════════════════════════════════════════

✓ Synthetic Market Data: {run.used_synthetic_data}
✓ Fastino AI: {run.used_fastino}
✓ LinkUp: {run.used_linkup}

═══════════════════════════════════════════════════════════════════════
BASE STRATEGY
═══════════════════════════════════════════════════════════════════════

Strategy ID: {run.base_strategy_id}
"""

        if run.base_metrics:
            summary += f"""
Metrics:
  • Sharpe Ratio: {run.base_metrics.get('sharpe_ratio', 'N/A')}
  • Total Return: {run.base_metrics.get('total_return', 'N/A')}
  • Win Rate: {run.base_metrics.get('win_rate', 'N/A')}
  • Max Drawdown: {run.base_metrics.get('max_drawdown', 'N/A')}
  • Num Trades: {run.base_metrics.get('num_trades', 'N/A')}
"""

        summary += f"""
═══════════════════════════════════════════════════════════════════════
FINAL STRATEGY
═══════════════════════════════════════════════════════════════════════

Strategy ID: {run.final_strategy_id}
"""

        if run.final_metrics:
            summary += f"""
Metrics:
  • Sharpe Ratio: {run.final_metrics.get('sharpe_ratio', 'N/A')}
  • Total Return: {run.final_metrics.get('total_return', 'N/A')}
  • Win Rate: {run.final_metrics.get('win_rate', 'N/A')}
  • Max Drawdown: {run.final_metrics.get('max_drawdown', 'N/A')}
  • Num Trades: {run.final_metrics.get('num_trades', 'N/A')}

IMPROVEMENT: {run.improvement_percentage}% (Sharpe Ratio)
"""

        summary += f"""
═══════════════════════════════════════════════════════════════════════
FASTINO AI USAGE
═══════════════════════════════════════════════════════════════════════

Total API Calls: {run.total_fastino_calls}
"""

        if run.fastino_calls:
            summary += "\nAPI Calls Made:\n"
            for i, call in enumerate(run.fastino_calls, 1):
                summary += f"\n{i}. {call['endpoint'].upper()}"
                summary += f"\n   Timestamp: {call['timestamp']}"
                if call.get('query'):
                    summary += f"\n   Query: {call['query'][:100]}..."
                if call.get('stage'):
                    summary += f"\n   Stage: {call['stage']}"
                if call.get('response_summary'):
                    summary += f"\n   Response: {call['response_summary'][:200]}..."
                if not call.get('success'):
                    summary += f"\n   ⚠️  Error: {call.get('error')}"
                summary += "\n"

        if run.fastino_insights_used:
            summary += "\nInsights Used:\n"
            for insight in run.fastino_insights_used:
                summary += f"  • {insight}\n"

        summary += f"""
═══════════════════════════════════════════════════════════════════════
LINKUP USAGE
═══════════════════════════════════════════════════════════════════════

Total API Calls: {run.total_linkup_calls}
"""

        if run.linkup_calls:
            summary += "\nAPI Calls Made:\n"
            for i, call in enumerate(run.linkup_calls, 1):
                summary += f"\n{i}. SEARCH: {call['query']}"
                summary += f"\n   Timestamp: {call['timestamp']}"
                summary += f"\n   Results: {call['num_results']} articles"
                if call.get('sentiment_score') is not None:
                    summary += f"\n   Sentiment: {call['sentiment_score']}"
                if call.get('top_headlines'):
                    summary += f"\n   Top Headlines:"
                    for headline in call['top_headlines'][:3]:
                        summary += f"\n     - {headline}"
                if not call.get('success'):
                    summary += f"\n   ⚠️  Error: {call.get('error')}"
                summary += "\n"

        summary += """
═══════════════════════════════════════════════════════════════════════
MARKET DATA SOURCE
═══════════════════════════════════════════════════════════════════════

NOTE: Price data for backtesting is SYNTHETIC (generated algorithmically)
      using Geometric Brownian Motion for realistic market simulation.

      LinkUp provides:
        • Real-time news articles
        • Sentiment analysis
        • Market context

      LinkUp does NOT provide:
        • Stock price OHLCV data
        • Historical price data
        • Trading signals

      For production use, integrate with:
        • Alpha Vantage
        • Yahoo Finance
        • Polygon.io
        • IEX Cloud
        • etc.

═══════════════════════════════════════════════════════════════════════

Log saved to: {filepath}
"""

        with open(filepath, 'w') as f:
            f.write(summary)

        print(f"📊 Evolution summary saved: {filepath}")


# Global logger instance
_logger = None

def get_evolution_logger() -> EvolutionLogger:
    """Get or create the global evolution logger."""
    global _logger
    if _logger is None:
        _logger = EvolutionLogger()
    return _logger

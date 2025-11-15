export interface StrategyParams {
  short_window: number
  long_window: number
  stop_loss: number
  take_profit: number
  position_size: number
}

export interface BacktestMetrics {
  total_return: number
  sharpe_ratio: number
  max_drawdown: number
  win_rate: number
  num_trades: number
  avg_trade_return: number
}

export interface Strategy {
  id: string
  name: string
  description: string
  params: StrategyParams
  metrics: BacktestMetrics | null
  generation: number
  parent_id: string | null
  created_at: string
  is_active: boolean
}

export interface Trade {
  id: string
  symbol: string
  trade_type: 'buy' | 'sell'
  quantity: number
  price: number
  timestamp: string
  source: 'strategy' | 'user_override' | 'user_manual'
  strategy_id?: string
  user_reasoning?: string
  pnl?: number
  pnl_percentage?: number
}

export interface NewsItem {
  title: string
  summary: string
  url: string
  published_at: string
  sentiment?: number
  relevance_score?: number
}

export interface StrategyEvolution {
  strategy_id: string
  generation: number
  metrics: BacktestMetrics
  timestamp: string
  improvement: number
}

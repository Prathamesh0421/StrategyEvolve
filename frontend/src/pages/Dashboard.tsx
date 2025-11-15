import { useEffect, useState } from 'react'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'
import { TrendingUp, Activity, Target, Award } from 'lucide-react'
import MetricCard from '../components/MetricCard'
import { strategiesApi, tradesApi } from '../services/api'
import type { Strategy, Trade } from '../types'

export default function Dashboard() {
  const [activeStrategy, setActiveStrategy] = useState<Strategy | null>(null)
  const [trades, setTrades] = useState<Trade[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    try {
      setLoading(true)
      const [strategyRes, tradesRes] = await Promise.all([
        strategiesApi.getActive().catch(() => null),
        tradesApi.getAll().catch(() => ({ data: [] })),
      ])

      if (strategyRes) {
        setActiveStrategy(strategyRes.data)
      }
      setTrades(tradesRes.data)
    } catch (error) {
      console.error('Failed to load dashboard data:', error)
    } finally {
      setLoading(false)
    }
  }

  const initializeStrategy = async () => {
    try {
      const res = await strategiesApi.initialize()
      setActiveStrategy(res.data)
    } catch (error) {
      console.error('Failed to initialize strategy:', error)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-500">Loading dashboard...</div>
      </div>
    )
  }

  if (!activeStrategy) {
    return (
      <div className="text-center py-12">
        <h2 className="text-2xl font-bold text-gray-900 mb-4">Welcome to StrategyEvolve</h2>
        <p className="text-gray-600 mb-8">Initialize your first strategy to get started</p>
        <button
          onClick={initializeStrategy}
          className="px-6 py-3 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
        >
          Initialize Base Strategy
        </button>
      </div>
    )
  }

  const metrics = activeStrategy.metrics

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-gray-600">Real-time strategy performance and metrics</p>
        </div>
        <div className="px-4 py-2 bg-blue-100 text-blue-800 rounded-lg text-sm font-medium">
          Generation {activeStrategy.generation}
        </div>
      </div>

      {/* Metrics Grid */}
      {metrics && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <MetricCard
            title="Total Return"
            value={metrics.total_return}
            format="percentage"
            icon={<TrendingUp className="w-5 h-5" />}
          />
          <MetricCard
            title="Sharpe Ratio"
            value={metrics.sharpe_ratio.toFixed(2)}
            icon={<Award className="w-5 h-5" />}
          />
          <MetricCard
            title="Win Rate"
            value={metrics.win_rate}
            format="percentage"
            icon={<Target className="w-5 h-5" />}
          />
          <MetricCard
            title="Total Trades"
            value={metrics.num_trades}
            icon={<Activity className="w-5 h-5" />}
          />
        </div>
      )}

      {/* Active Strategy Info */}
      <div className="bg-white rounded-lg border border-gray-200 p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Active Strategy</h2>
        <div className="space-y-3">
          <div className="flex justify-between">
            <span className="text-gray-600">Name:</span>
            <span className="font-medium">{activeStrategy.name}</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-600">Description:</span>
            <span className="font-medium">{activeStrategy.description}</span>
          </div>
          <div className="grid grid-cols-2 gap-4 pt-4 border-t">
            <div>
              <p className="text-sm text-gray-600">Short Window</p>
              <p className="text-lg font-semibold">{activeStrategy.params.short_window}</p>
            </div>
            <div>
              <p className="text-sm text-gray-600">Long Window</p>
              <p className="text-lg font-semibold">{activeStrategy.params.long_window}</p>
            </div>
            <div>
              <p className="text-sm text-gray-600">Stop Loss</p>
              <p className="text-lg font-semibold">{(activeStrategy.params.stop_loss * 100).toFixed(1)}%</p>
            </div>
            <div>
              <p className="text-sm text-gray-600">Take Profit</p>
              <p className="text-lg font-semibold">{(activeStrategy.params.take_profit * 100).toFixed(1)}%</p>
            </div>
          </div>
        </div>
      </div>

      {/* Recent Trades */}
      <div className="bg-white rounded-lg border border-gray-200 p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Recent Trades</h2>
        {trades.length === 0 ? (
          <p className="text-gray-500 text-center py-8">No trades yet</p>
        ) : (
          <div className="space-y-2">
            {trades.slice(0, 5).map((trade) => (
              <div key={trade.id} className="flex items-center justify-between py-2 border-b last:border-b-0">
                <div className="flex items-center space-x-3">
                  <div
                    className={`px-2 py-1 rounded text-xs font-medium ${
                      trade.trade_type === 'buy' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                    }`}
                  >
                    {trade.trade_type.toUpperCase()}
                  </div>
                  <span className="font-medium">{trade.symbol}</span>
                </div>
                <div className="text-right">
                  <p className="font-medium">${trade.price.toFixed(2)}</p>
                  <p className="text-sm text-gray-500">{trade.quantity.toFixed(2)} shares</p>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

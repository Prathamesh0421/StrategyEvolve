import { useState, useEffect } from 'react'
import { CheckCircle, Circle } from 'lucide-react'
import { strategiesApi } from '../services/api'
import type { Strategy } from '../types'

export default function Strategies() {
  const [strategies, setStrategies] = useState<Strategy[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadStrategies()
  }, [])

  const loadStrategies = async () => {
    try {
      setLoading(true)
      const res = await strategiesApi.getAll()
      setStrategies(res.data.sort((a, b) => b.generation - a.generation))
    } catch (error) {
      console.error('Failed to load strategies:', error)
    } finally {
      setLoading(false)
    }
  }

  const activateStrategy = async (id: string) => {
    try {
      await strategiesApi.activate(id)
      await loadStrategies()
    } catch (error) {
      console.error('Failed to activate strategy:', error)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-500">Loading strategies...</div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Strategies</h1>
        <p className="text-gray-600">All strategy variants across generations</p>
      </div>

      {/* Strategies List */}
      <div className="space-y-4">
        {strategies.length === 0 ? (
          <div className="bg-white rounded-lg border border-gray-200 p-12 text-center">
            <p className="text-gray-500">No strategies yet. Initialize one from the dashboard.</p>
          </div>
        ) : (
          strategies.map((strategy) => (
            <div
              key={strategy.id}
              className={`bg-white rounded-lg border-2 p-6 transition-all ${
                strategy.is_active ? 'border-primary-500 shadow-md' : 'border-gray-200'
              }`}
            >
              <div className="flex items-start justify-between mb-4">
                <div className="flex items-start space-x-4">
                  <button
                    onClick={() => activateStrategy(strategy.id)}
                    className="mt-1"
                  >
                    {strategy.is_active ? (
                      <CheckCircle className="w-6 h-6 text-primary-600" />
                    ) : (
                      <Circle className="w-6 h-6 text-gray-300 hover:text-primary-400 transition-colors" />
                    )}
                  </button>
                  <div>
                    <h3 className="text-lg font-semibold text-gray-900">{strategy.name}</h3>
                    <p className="text-sm text-gray-600">{strategy.description}</p>
                  </div>
                </div>
                <div className="px-3 py-1 bg-blue-100 text-blue-800 rounded-full text-sm font-medium">
                  Gen {strategy.generation}
                </div>
              </div>

              {/* Parameters */}
              <div className="grid grid-cols-2 md:grid-cols-5 gap-4 mb-4">
                <div>
                  <p className="text-xs text-gray-500">Short MA</p>
                  <p className="font-medium">{strategy.params.short_window}</p>
                </div>
                <div>
                  <p className="text-xs text-gray-500">Long MA</p>
                  <p className="font-medium">{strategy.params.long_window}</p>
                </div>
                <div>
                  <p className="text-xs text-gray-500">Stop Loss</p>
                  <p className="font-medium">{(strategy.params.stop_loss * 100).toFixed(1)}%</p>
                </div>
                <div>
                  <p className="text-xs text-gray-500">Take Profit</p>
                  <p className="font-medium">{(strategy.params.take_profit * 100).toFixed(1)}%</p>
                </div>
                <div>
                  <p className="text-xs text-gray-500">Position Size</p>
                  <p className="font-medium">{(strategy.params.position_size * 100).toFixed(1)}%</p>
                </div>
              </div>

              {/* Metrics */}
              {strategy.metrics && (
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4 pt-4 border-t">
                  <div>
                    <p className="text-xs text-gray-500">Total Return</p>
                    <p className={`font-semibold ${strategy.metrics.total_return >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                      {(strategy.metrics.total_return * 100).toFixed(2)}%
                    </p>
                  </div>
                  <div>
                    <p className="text-xs text-gray-500">Sharpe Ratio</p>
                    <p className="font-semibold">{strategy.metrics.sharpe_ratio.toFixed(2)}</p>
                  </div>
                  <div>
                    <p className="text-xs text-gray-500">Win Rate</p>
                    <p className="font-semibold">{(strategy.metrics.win_rate * 100).toFixed(1)}%</p>
                  </div>
                  <div>
                    <p className="text-xs text-gray-500">Max Drawdown</p>
                    <p className="font-semibold text-red-600">{(strategy.metrics.max_drawdown * 100).toFixed(2)}%</p>
                  </div>
                </div>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  )
}

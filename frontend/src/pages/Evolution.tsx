import { useState, useEffect } from 'react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, LineChart, Line } from 'recharts'
import { Zap, TrendingUp, Brain, Globe } from 'lucide-react'
import { evolutionApi, strategiesApi } from '../services/api'
import type { Strategy } from '../types'

export default function Evolution() {
  const [activeStrategy, setActiveStrategy] = useState<Strategy | null>(null)
  const [evolving, setEvolving] = useState(false)
  const [evolutionResult, setEvolutionResult] = useState<any>(null)
  const [comparison, setComparison] = useState<any>(null)

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    try {
      const [strategyRes, comparisonRes] = await Promise.all([
        strategiesApi.getActive().catch(() => null),
        evolutionApi.getComparison().catch(() => ({ data: { strategies: [] } })),
      ])

      if (strategyRes) {
        setActiveStrategy(strategyRes.data)
      }
      setComparison(comparisonRes.data)
    } catch (error) {
      console.error('Failed to load evolution data:', error)
    }
  }

  const triggerEvolution = async () => {
    if (!activeStrategy) return

    setEvolving(true)
    try {
      const res = await evolutionApi.evolve(activeStrategy.id, 8, 2)
      setEvolutionResult(res.data)
      await loadData()
    } catch (error) {
      console.error('Evolution failed:', error)
      alert('Evolution failed. Please check console for details.')
    } finally {
      setEvolving(false)
    }
  }

  const triggerFullEvolution = async () => {
    setEvolving(true)
    try {
      const res = await evolutionApi.triggerFullEvolution()
      setEvolutionResult(res.data)
      await loadData()
      alert('Full evolution cycle completed successfully!')
    } catch (error) {
      console.error('Full evolution failed:', error)
      alert('Full evolution failed. Please check console for details.')
    } finally {
      setEvolving(false)
    }
  }

  const activateEvolved = async () => {
    if (!evolutionResult?.evolved_strategy) return

    try {
      await strategiesApi.activate(evolutionResult.evolved_strategy.id)
      await loadData()
      alert('Evolved strategy activated!')
    } catch (error) {
      console.error('Failed to activate strategy:', error)
    }
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Strategy Evolution</h1>
          <p className="text-gray-600">Three evolution loops working together</p>
        </div>
      </div>

      {/* Evolution Loops */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <div className="flex items-center space-x-3 mb-4">
            <div className="w-10 h-10 bg-blue-100 rounded-lg flex items-center justify-center">
              <TrendingUp className="w-5 h-5 text-blue-600" />
            </div>
            <div>
              <h3 className="font-semibold text-gray-900">Loop 1</h3>
              <p className="text-sm text-gray-600">Quantitative</p>
            </div>
          </div>
          <p className="text-sm text-gray-700">
            Genetic algorithm-based optimization. Generates variants, backtests them, and selects the best performers.
          </p>
        </div>

        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <div className="flex items-center space-x-3 mb-4">
            <div className="w-10 h-10 bg-purple-100 rounded-lg flex items-center justify-center">
              <Brain className="w-5 h-5 text-purple-600" />
            </div>
            <div>
              <h3 className="font-semibold text-gray-900">Loop 2</h3>
              <p className="text-sm text-gray-600">Behavioral</p>
            </div>
          </div>
          <p className="text-sm text-gray-700">
            Fastino learns your trading patterns, discovers your edge, and personalizes the strategy to match your style.
          </p>
        </div>

        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <div className="flex items-center space-x-3 mb-4">
            <div className="w-10 h-10 bg-green-100 rounded-lg flex items-center justify-center">
              <Globe className="w-5 h-5 text-green-600" />
            </div>
            <div>
              <h3 className="font-semibold text-gray-900">Loop 3</h3>
              <p className="text-sm text-gray-600">Contextual</p>
            </div>
          </div>
          <p className="text-sm text-gray-700">
            LinkUp provides real-time market intelligence, news sentiment, and context for smarter decisions.
          </p>
        </div>
      </div>

      {/* Evolution Controls */}
      <div className="bg-white rounded-lg border border-gray-200 p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Evolution Controls</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <button
            onClick={triggerEvolution}
            disabled={evolving || !activeStrategy}
            className="px-6 py-4 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors disabled:bg-gray-300 disabled:cursor-not-allowed flex items-center justify-center space-x-2"
          >
            <TrendingUp className="w-5 h-5" />
            <span>{evolving ? 'Evolving...' : 'Run Quantitative Evolution'}</span>
          </button>

          <button
            onClick={triggerFullEvolution}
            disabled={evolving}
            className="px-6 py-4 bg-gradient-to-r from-blue-600 via-purple-600 to-green-600 text-white rounded-lg hover:opacity-90 transition-opacity disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center space-x-2"
          >
            <Zap className="w-5 h-5" />
            <span>{evolving ? 'Evolving...' : 'Trigger Full Evolution (All 3 Loops)'}</span>
          </button>
        </div>
      </div>

      {/* Evolution Result */}
      {evolutionResult && (
        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-gray-900">Evolution Result</h2>
            {evolutionResult.evolved_strategy && (
              <button
                onClick={activateEvolved}
                className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors"
              >
                Activate Evolved Strategy
              </button>
            )}
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Parent Strategy */}
            <div className="space-y-3">
              <h3 className="font-medium text-gray-700">Parent Strategy</h3>
              <div className="bg-gray-50 rounded p-4 space-y-2">
                <div className="flex justify-between">
                  <span className="text-sm text-gray-600">Sharpe Ratio:</span>
                  <span className="font-medium">
                    {evolutionResult.parent_strategy?.metrics?.sharpe_ratio?.toFixed(2) || 'N/A'}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-gray-600">Total Return:</span>
                  <span className="font-medium">
                    {((evolutionResult.parent_strategy?.metrics?.total_return || 0) * 100).toFixed(2)}%
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-gray-600">Win Rate:</span>
                  <span className="font-medium">
                    {((evolutionResult.parent_strategy?.metrics?.win_rate || 0) * 100).toFixed(2)}%
                  </span>
                </div>
              </div>
            </div>

            {/* Evolved Strategy */}
            <div className="space-y-3">
              <h3 className="font-medium text-gray-700">Evolved Strategy</h3>
              <div className="bg-green-50 rounded p-4 space-y-2">
                <div className="flex justify-between">
                  <span className="text-sm text-gray-600">Sharpe Ratio:</span>
                  <span className="font-medium text-green-700">
                    {evolutionResult.evolved_strategy?.metrics?.sharpe_ratio?.toFixed(2) || 'N/A'}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-gray-600">Total Return:</span>
                  <span className="font-medium text-green-700">
                    {((evolutionResult.evolved_strategy?.metrics?.total_return || 0) * 100).toFixed(2)}%
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-sm text-gray-600">Win Rate:</span>
                  <span className="font-medium text-green-700">
                    {((evolutionResult.evolved_strategy?.metrics?.win_rate || 0) * 100).toFixed(2)}%
                  </span>
                </div>
              </div>
            </div>
          </div>

          {/* Improvement Metrics */}
          {evolutionResult.improvement && (
            <div className="mt-4 pt-4 border-t">
              <h3 className="font-medium text-gray-700 mb-3">Improvement</h3>
              <div className="grid grid-cols-3 gap-4">
                <div className="text-center">
                  <p className="text-sm text-gray-600">Sharpe Ratio</p>
                  <p className={`text-2xl font-bold ${evolutionResult.improvement.sharpe_ratio >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                    {evolutionResult.improvement.sharpe_ratio >= 0 ? '+' : ''}
                    {evolutionResult.improvement.sharpe_ratio?.toFixed(2) || 0}
                  </p>
                </div>
                <div className="text-center">
                  <p className="text-sm text-gray-600">Total Return</p>
                  <p className={`text-2xl font-bold ${evolutionResult.improvement.total_return >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                    {evolutionResult.improvement.total_return >= 0 ? '+' : ''}
                    {(evolutionResult.improvement.total_return * 100)?.toFixed(2) || 0}%
                  </p>
                </div>
                <div className="text-center">
                  <p className="text-sm text-gray-600">Win Rate</p>
                  <p className={`text-2xl font-bold ${evolutionResult.improvement.win_rate >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                    {evolutionResult.improvement.win_rate >= 0 ? '+' : ''}
                    {(evolutionResult.improvement.win_rate * 100)?.toFixed(2) || 0}%
                  </p>
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Strategy Comparison Chart */}
      {comparison?.strategies && comparison.strategies.length > 0 && (
        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Strategy Evolution History</h2>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={comparison.strategies}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="generation" label={{ value: 'Generation', position: 'insideBottom', offset: -5 }} />
              <YAxis />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="sharpe_ratio" stroke="#0ea5e9" name="Sharpe Ratio" />
              <Line type="monotone" dataKey="win_rate" stroke="#10b981" name="Win Rate" />
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  )
}

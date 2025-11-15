import { useState, useEffect } from 'react'
import { ArrowUpCircle, ArrowDownCircle, User, Cpu } from 'lucide-react'
import { format } from 'date-fns'
import { tradesApi } from '../services/api'
import type { Trade } from '../types'

export default function Trades() {
  const [trades, setTrades] = useState<Trade[]>([])
  const [userBehavior, setUserBehavior] = useState<any>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    try {
      setLoading(true)
      const [tradesRes, behaviorRes] = await Promise.all([
        tradesApi.getAll(),
        tradesApi.getUserBehavior().catch(() => ({ data: null })),
      ])

      setTrades(tradesRes.data)
      if (behaviorRes.data) {
        setUserBehavior(behaviorRes.data)
      }
    } catch (error) {
      console.error('Failed to load trades:', error)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-500">Loading trades...</div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Trade History</h1>
        <p className="text-gray-600">All executed trades and behavioral insights</p>
      </div>

      {/* User Behavior Insights */}
      {userBehavior && (
        <div className="bg-white rounded-lg border border-gray-200 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Behavioral Insights (Fastino)</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div>
              <p className="text-sm text-gray-600 mb-1">Total Trades</p>
              <p className="text-2xl font-bold text-gray-900">{userBehavior.total_trades}</p>
            </div>
            <div>
              <p className="text-sm text-gray-600 mb-1">Override Rate</p>
              <p className="text-2xl font-bold text-gray-900">
                {(userBehavior.override_rate * 100).toFixed(1)}%
              </p>
            </div>
            <div>
              <p className="text-sm text-gray-600 mb-1">Risk Tolerance</p>
              <div className="flex items-center space-x-2">
                <div className="flex-1 bg-gray-200 rounded-full h-2">
                  <div
                    className="bg-primary-600 h-2 rounded-full transition-all"
                    style={{ width: `${userBehavior.risk_tolerance * 100}%` }}
                  />
                </div>
                <span className="text-sm font-medium">
                  {(userBehavior.risk_tolerance * 100).toFixed(0)}%
                </span>
              </div>
            </div>
          </div>
          {userBehavior.learned_edge && (
            <div className="mt-4 pt-4 border-t">
              <p className="text-sm text-gray-600 mb-2">Learned Trading Edge</p>
              <p className="text-gray-900">{userBehavior.learned_edge}</p>
            </div>
          )}
        </div>
      )}

      {/* Trades Table */}
      <div className="bg-white rounded-lg border border-gray-200 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50 border-b border-gray-200">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Type
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Symbol
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Quantity
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Price
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Source
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  Time
                </th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                  P&L
                </th>
              </tr>
            </thead>
            <tbody className="bg-white divide-y divide-gray-200">
              {trades.length === 0 ? (
                <tr>
                  <td colSpan={7} className="px-6 py-12 text-center text-gray-500">
                    No trades yet
                  </td>
                </tr>
              ) : (
                trades.map((trade) => (
                  <tr key={trade.id} className="hover:bg-gray-50">
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="flex items-center space-x-2">
                        {trade.trade_type === 'buy' ? (
                          <ArrowUpCircle className="w-5 h-5 text-green-600" />
                        ) : (
                          <ArrowDownCircle className="w-5 h-5 text-red-600" />
                        )}
                        <span className={`font-medium ${trade.trade_type === 'buy' ? 'text-green-600' : 'text-red-600'}`}>
                          {trade.trade_type.toUpperCase()}
                        </span>
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap font-medium text-gray-900">
                      {trade.symbol}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-gray-700">
                      {trade.quantity.toFixed(2)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-gray-700">
                      ${trade.price.toFixed(2)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="flex items-center space-x-2">
                        {trade.source === 'strategy' ? (
                          <>
                            <Cpu className="w-4 h-4 text-blue-600" />
                            <span className="text-sm text-gray-600">Strategy</span>
                          </>
                        ) : (
                          <>
                            <User className="w-4 h-4 text-purple-600" />
                            <span className="text-sm text-gray-600">User</span>
                          </>
                        )}
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                      {format(new Date(trade.timestamp), 'MMM dd, HH:mm')}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      {trade.pnl !== undefined && trade.pnl !== null ? (
                        <span className={`font-medium ${trade.pnl >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                          {trade.pnl >= 0 ? '+' : ''}${trade.pnl.toFixed(2)}
                        </span>
                      ) : (
                        <span className="text-gray-400">-</span>
                      )}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

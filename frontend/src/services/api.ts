import axios from 'axios'
import type { Strategy, Trade, NewsItem, StrategyEvolution } from '../types'

const api = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
})

export const strategiesApi = {
  getAll: () => api.get<Strategy[]>('/strategies'),
  getById: (id: string) => api.get<Strategy>(`/strategies/${id}`),
  initialize: () => api.post<Strategy>('/strategies/initialize'),
  getActive: () => api.get<Strategy>('/strategies/active/current'),
  activate: (id: string) => api.post<Strategy>(`/strategies/${id}/activate`),
  backtest: (id: string) => api.post<Strategy>(`/strategies/${id}/backtest`),
}

export const evolutionApi = {
  evolve: (strategyId: string, numVariants = 10, numGenerations = 3) =>
    api.post('/evolution/evolve', { strategy_id: strategyId, num_variants: numVariants, num_generations: numGenerations }),
  personalize: (strategyId: string, riskTolerance = 0.5) =>
    api.post<Strategy>('/evolution/personalize', { strategy_id: strategyId, risk_tolerance: riskTolerance }),
  getHistory: () => api.get<StrategyEvolution[]>('/evolution/history'),
  getComparison: () => api.get('/evolution/metrics/comparison'),
  triggerFullEvolution: () => api.post('/evolution/trigger-full-evolution'),
}

export const tradesApi = {
  getAll: () => api.get<Trade[]>('/trades'),
  getById: (id: string) => api.get<Trade>(`/trades/${id}`),
  create: (trade: Partial<Trade>) => api.post<Trade>('/trades', trade),
  execute: (params: {
    symbol: string
    trade_type: 'buy' | 'sell'
    quantity: number
    price: number
    source?: string
    strategy_id?: string
    user_reasoning?: string
  }) => api.post('/trades/execute', params),
  getUserBehavior: () => api.get('/trades/user/behavior'),
  registerUser: () => api.post('/trades/user/register'),
}

export const marketApi = {
  getNews: (symbol: string, limit = 10) => api.get<NewsItem[]>(`/market/news/${symbol}?limit=${limit}`),
  getSentiment: (symbol: string) => api.get(`/market/sentiment/${symbol}`),
  getContext: (symbol: string, currentPrice: number) =>
    api.get(`/market/context/${symbol}?current_price=${currentPrice}`),
  getEarnings: (symbol: string) => api.get(`/market/earnings/${symbol}`),
  getMacroContext: () => api.get('/market/macro/context'),
}

export default api

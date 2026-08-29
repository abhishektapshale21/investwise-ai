import axios from 'axios'
import type {
  FinancialPlan, FinancialProfileInput, Goal, GoalInput, SimulatorResult, User,
} from '../types'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

export const api = axios.create({ baseURL: API_BASE_URL })

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('investwise_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('investwise_token')
      localStorage.removeItem('investwise_user')
      if (!window.location.pathname.startsWith('/login')) {
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  },
)

export interface AuthResponse {
  access_token: string
  token_type: string
  user: User
}

export const authApi = {
  register: (name: string, email: string, password: string) =>
    api.post<AuthResponse>('/api/auth/register', { name, email, password }).then((r) => r.data),
  login: (email: string, password: string) =>
    api.post<AuthResponse>('/api/auth/login', { email, password }).then((r) => r.data),
  me: () => api.get<User>('/api/auth/me').then((r) => r.data),
}

export const profileApi = {
  get: () => api.get('/api/profile').then((r) => r.data),
  save: (payload: FinancialProfileInput) => api.post('/api/profile', payload).then((r) => r.data),
}

export const goalsApi = {
  list: () => api.get<Goal[]>('/api/goals').then((r) => r.data),
  create: (payload: GoalInput) => api.post<Goal>('/api/goals', payload).then((r) => r.data),
  update: (id: number, payload: GoalInput) => api.put<Goal>(`/api/goals/${id}`, payload).then((r) => r.data),
  remove: (id: number) => api.delete(`/api/goals/${id}`),
}

export const planApi = {
  generate: (assumptions?: { inflation_rate?: number; safe_withdrawal_rate?: number; expected_annual_return?: number | null }) =>
    api.post<FinancialPlan>('/api/financial-plan/generate', { assumptions: assumptions ?? {} }).then((r) => r.data),
  latest: () => api.get<FinancialPlan>('/api/financial-plan/latest').then((r) => r.data),
}

export const simulatorApi = {
  calculate: (payload: {
    monthly_income?: number
    monthly_investment_override?: number
    retirement_age?: number
    expected_return?: number
    inflation_rate?: number
  }) => api.post<SimulatorResult>('/api/simulator/calculate', payload).then((r) => r.data),
}

export const aiApi = {
  explainPlan: (planId?: number) =>
    api.post<{ plan_id: number; explanation: string; source: string }>('/api/ai/explain-plan', { plan_id: planId }).then((r) => r.data),
}

export const marketIntelligenceApi = {
  getOverview: () => api.get<any>('/api/market-intelligence/overview').then((r) => r.data),
  getNews: (params?: { category?: string; sector?: string; sentiment?: string; search?: string; importance_min?: number; limit?: number; offset?: number }) =>
    api.get<{ total: number; offset: number; limit: number; articles: any[]; available_categories: string[]; available_sectors: string[] }>('/api/market-intelligence/news', { params }).then((r) => r.data),
  getPersonalizedNews: (limit: number = 15) =>
    api.get<{ user_id: number; personalized_articles: any[]; has_custom_holdings: boolean; detected_risk_profile: string }>('/api/market-intelligence/personalized', { params: { limit } }).then((r) => r.data),
  getSectors: () =>
    api.get<{ sectors: any[] }>('/api/market-intelligence/sectors').then((r) => r.data),
  getSentimentHistory: (limit: number = 14) =>
    api.get<{ history: any[] }>('/api/market-intelligence/sentiment-history', { params: { limit } }).then((r) => r.data),
  getPortfolioImpact: () =>
    api.get<{ user_id: number; portfolio_impacts: any[] }>('/api/market-intelligence/portfolio-impact').then((r) => r.data),
  refresh: () =>
    api.post<{ status: string; market_regime: string; overall_sentiment: string; sentiment_score: number; articles_processed: number }>('/api/market-intelligence/refresh').then((r) => r.data),
}

export const stocksApi = {
  getTop5: (period: string = 'overall', sector?: string, limit: number = 5) =>
    api.get<{ period: string; sector_filter: string; count: number; rankings: any[]; disclaimer: string }>(
      '/api/stocks/top-5',
      { params: { period, sector: sector || undefined, limit } }
    ).then((r) => r.data),
  getAnalysis: (symbol: string) =>
    api.get<any>(`/api/stocks/${symbol}/analysis`).then((r) => r.data),
  getHistory: (symbol: string, days: number = 365) =>
    api.get<{ symbol: string; data_points: number; history: any[] }>(`/api/stocks/${symbol}/history`, { params: { days } }).then((r) => r.data),
  getNews: (symbol: string) =>
    api.get<any>(`/api/stocks/${symbol}/news`).then((r) => r.data),
  getSectors: () =>
    api.get<{ sectors: any[] }>('/api/stocks/sectors').then((r) => r.data),
}

export const mutualFundsApi = {
  getTop5: (period: string = 'overall', category: string = 'all', limit: number = 5) =>
    api.get<{ period: string; category_filter: string; count: number; rankings: any[]; disclaimer: string }>(
      '/api/mutual-funds/top-5',
      { params: { period, category: category || 'all', limit } }
    ).then((r) => r.data),
  getAnalysis: (schemeCode: string) =>
    api.get<any>(`/api/mutual-funds/${schemeCode}/analysis`).then((r) => r.data),
  getHistory: (schemeCode: string, days: number = 365) =>
    api.get<{ scheme_code: string; data_points: number; nav_history: any[] }>(`/api/mutual-funds/${schemeCode}/history`, { params: { days } }).then((r) => r.data),
  getNews: (schemeCode: string) =>
    api.get<any>(`/api/mutual-funds/${schemeCode}/news`).then((r) => r.data),
  compare: (schemeCodes: string[]) =>
    api.get<{ count: number; funds: any[] }>('/api/mutual-funds/compare', { params: { scheme_codes: schemeCodes.join(',') } }).then((r) => r.data),
}

export const marketAnalyzerApi = {
  getLastUpdate: () =>
    api.get<{ status: string; last_updated: string; stocks_tracked: number; funds_tracked: number; schedule: string }>('/api/market-analyzer/last-update').then((r) => r.data),
  refresh: () =>
    api.post<any>('/api/market-analyzer/refresh').then((r) => r.data),
  getPersonalized: () =>
    api.get<any>('/api/market-analyzer/personalized').then((r) => r.data),
}

export const modelMetricsApi = {
  getSummary: () =>
    api.get<any>('/api/model-metrics/summary').then((r) => r.data),
  getHistory: (modelName?: string) =>
    api.get<{ history: any }>('/api/model-metrics/history', { params: { model_name: modelName || undefined } }).then((r) => r.data),
  evaluate: () =>
    api.post<any>('/api/model-metrics/evaluate').then((r) => r.data),
  submitFeedback: (payload: { feedback_type: string; rating: number; is_helpful: boolean; comment?: string; target_id?: string }) =>
    api.post<any>('/api/model-metrics/feedback', payload).then((r) => r.data),
}

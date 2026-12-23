import React, { useEffect, useState } from 'react'
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
} from 'recharts'
import AppLayout from '../components/AppLayout'
import { stocksApi, marketAnalyzerApi } from '../services/api'
import type {
  StockRankingItem,
  StockAnalysisData,
  StockHistoryPoint,
  PersonalizedMarketAnalysis,
} from '../types'

const fmt = (n: number) => `₹${Math.round(n).toLocaleString('en-IN')}`
const fmtDec = (n: number) => `₹${n.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`

const PERIOD_OPTIONS = [
  { id: 'overall', label: 'Overall Best (Multi-Factor)' },
  { id: '1d', label: '1 Day' },
  { id: '1w', label: '1 Week' },
  { id: '1m', label: '1 Month' },
  { id: '3m', label: '3 Months' },
  { id: '6m', label: '6 Months' },
  { id: '1y', label: '1 Year' },
  { id: '3y', label: '3 Years CAGR' },
  { id: 'risk_adjusted', label: 'Best Risk-Adjusted' },
]

export default function StockAnalyzer() {
  const [selectedPeriod, setSelectedPeriod] = useState('overall')
  const [selectedSector, setSelectedSector] = useState('all')
  const [rankings, setRankings] = useState<StockRankingItem[]>([])
  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [lastUpdated, setLastUpdated] = useState<string>('')
  
  // Selected stock modal
  const [selectedSymbol, setSelectedSymbol] = useState<string | null>(null)
  const [analysisData, setAnalysisData] = useState<StockAnalysisData | null>(null)
  const [historyData, setHistoryData] = useState<StockHistoryPoint[]>([])
  const [stockNews, setStockNews] = useState<any>(null)
  const [loadingModal, setLoadingModal] = useState(false)

  // Personalized suitability data
  const [personalizedData, setPersonalizedData] = useState<PersonalizedMarketAnalysis | null>(null)

  const loadRankings = async (period: string, sector: string) => {
    setLoading(true)
    try {
      const data = await stocksApi.getTop5(period, sector === 'all' ? undefined : sector, 5)
      setRankings(data.rankings || [])
    } catch (err) {
      console.error('Failed to load stock rankings:', err)
    } finally {
      setLoading(false)
    }
  }

  const loadStatusAndPersonalized = async () => {
    try {
      const status = await marketAnalyzerApi.getLastUpdate()
      if (status.last_updated) {
        setLastUpdated(new Date(status.last_updated).toLocaleString('en-IN', { timeZone: 'Asia/Kolkata' }))
      }
      const pData = await marketAnalyzerApi.getPersonalized()
      setPersonalizedData(pData)
    } catch (err) {
      console.error('Failed to load status:', err)
    }
  }

  useEffect(() => {
    loadRankings(selectedPeriod, selectedSector)
  }, [selectedPeriod, selectedSector])

  useEffect(() => {
    loadStatusAndPersonalized()
  }, [])

  const handleRefresh = async () => {
    setRefreshing(true)
    try {
      await marketAnalyzerApi.refresh()
      await loadRankings(selectedPeriod, selectedSector)
      await loadStatusAndPersonalized()
    } catch (err) {
      console.error('Refresh error:', err)
    } finally {
      setRefreshing(false)
    }
  }

  const openStockModal = async (symbol: string) => {
    setSelectedSymbol(symbol)
    setLoadingModal(true)
    try {
      const [analysis, hist, news] = await Promise.all([
        stocksApi.getAnalysis(symbol),
        stocksApi.getHistory(symbol, 180),
        stocksApi.getNews(symbol),
      ])
      setAnalysisData(analysis)
      setHistoryData(hist.history || [])
      setStockNews(news)
    } catch (err) {
      console.error('Failed to load stock detail:', err)
    } finally {
      setLoadingModal(false)
    }
  }

  const closeModal = () => {
    setSelectedSymbol(null)
    setAnalysisData(null)
    setHistoryData([])
    setStockNews(null)
  }

  const getRankDeltaBadge = (change: string, delta: number, streak: number) => {
    if (change === 'new') {
      return (
        <span className="px-2 py-0.5 rounded-md text-[11px] font-bold bg-blue-100 text-blue-800 dark:bg-blue-950 dark:text-blue-300">
          ✨ New
        </span>
      )
    }
    if (change === 'up') {
      return (
        <span className="px-2 py-0.5 rounded-md text-[11px] font-bold bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300">
          ↑ {delta}
        </span>
      )
    }
    if (change === 'down') {
      return (
        <span className="px-2 py-0.5 rounded-md text-[11px] font-bold bg-rose-100 text-rose-800 dark:bg-rose-950 dark:text-rose-300">
          ↓ {delta}
        </span>
      )
    }
    return (
      <span className="px-2 py-0.5 rounded-md text-[11px] font-bold bg-slate-100 text-slate-700 dark:bg-ink-700 dark:text-slate-300">
        — {streak > 1 ? `🔥 ${streak}d` : ''}
      </span>
    )
  }

  return (
    <AppLayout>
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-6">
        <div>
          <div className="flex items-center gap-3">
            <h1 className="text-2xl font-black tracking-tight text-slate-900 dark:text-white">
              Stock Market Performance Analyzer
            </h1>
            <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300">
              NSE / BSE Live
            </span>
          </div>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
            Automated multi-factor quantitative rankings updated daily across Indian equities.
            {lastUpdated && <span> Last calculated: <strong>{lastUpdated} IST</strong></span>}
          </p>
        </div>

        <button
          onClick={handleRefresh}
          disabled={refreshing}
          className="btn-secondary self-start md:self-auto flex items-center gap-2 text-xs py-2 px-3.5"
        >
          <span>{refreshing ? '🔄 Updating Data…' : '🔄 Refresh Data'}</span>
        </button>
      </div>

      {/* Mandatory Disclaimer Alert */}
      <div className="p-3.5 mb-6 rounded-xl bg-amber-50/80 dark:bg-amber-950/30 border border-amber-200/80 dark:border-amber-900/50 text-xs text-amber-900 dark:text-amber-300 flex items-start gap-2.5">
        <span className="text-base shrink-0">⚠️</span>
        <p className="leading-relaxed">
          <strong>Mandatory Disclaimer:</strong> Past performance does not guarantee future returns.
          Rankings are generated using historical price movements, financial fundamentals, and configurable quantitative metrics for research and educational purposes. These rankings are not personalized investment advice.
        </p>
      </div>

      {/* Filter Toolbar */}
      <div className="card mb-6 space-y-4">
        <div>
          <label className="block text-xs font-bold text-slate-500 uppercase tracking-wider mb-2">
            Ranking Timeframe & Methodology
          </label>
          <div className="flex flex-wrap gap-2">
            {PERIOD_OPTIONS.map((opt) => (
              <button
                key={opt.id}
                onClick={() => setSelectedPeriod(opt.id)}
                className={`px-3 py-1.5 rounded-xl text-xs font-medium transition-all ${
                  selectedPeriod === opt.id
                    ? 'bg-brand-600 text-white shadow-sm font-semibold'
                    : 'bg-slate-100 dark:bg-ink-700 text-slate-600 dark:text-slate-300 hover:bg-slate-200 dark:hover:bg-ink-600'
                }`}
              >
                {opt.label}
              </button>
            ))}
          </div>
        </div>

        <div className="flex items-center gap-3 pt-2 border-t border-slate-100 dark:border-ink-700">
          <span className="text-xs font-bold text-slate-500 uppercase">Sector Filter:</span>
          <select
            value={selectedSector}
            onChange={(e) => setSelectedSector(e.target.value)}
            className="input text-xs py-1 px-3 w-auto"
          >
            <option value="all">All Sectors</option>
            <option value="Banking">Banking</option>
            <option value="IT">IT Services</option>
            <option value="Energy">Energy</option>
            <option value="Auto">Auto</option>
            <option value="Pharma">Pharma</option>
            <option value="FMCG">FMCG</option>
            <option value="Infrastructure">Infrastructure</option>
            <option value="Defense">Defense</option>
            <option value="Retail">Retail</option>
            <option value="Financial Services">Financial Services</option>
          </select>
        </div>
      </div>

      {/* Top 5 Stocks Cards Section */}
      <div className="mb-8">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-bold text-slate-900 dark:text-white flex items-center gap-2">
            <span>🏆 Top 5 Stocks</span>
            <span className="text-xs font-normal text-slate-500">
              ({PERIOD_OPTIONS.find((p) => p.id === selectedPeriod)?.label})
            </span>
          </h2>
          <span className="text-xs text-slate-500">Showing top 5 ranked by quantitative score</span>
        </div>

        {loading ? (
          <div className="flex justify-center py-20 card">
            <div className="h-8 w-8 animate-spin rounded-full border-4 border-brand-500 border-t-transparent" />
          </div>
        ) : rankings.length === 0 ? (
          <div className="card text-center py-12">
            <p className="text-slate-500">No stocks found matching the selected criteria.</p>
          </div>
        ) : (
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
            {rankings.map((stock) => (
              <div
                key={stock.symbol}
                className="card border border-slate-200/80 dark:border-ink-700 hover:border-brand-500 dark:hover:border-brand-500 transition-all flex flex-col justify-between"
              >
                <div>
                  {/* Top Bar with Rank */}
                  <div className="flex items-start justify-between gap-2 mb-3">
                    <div className="flex items-center gap-2">
                      <span className="flex items-center justify-center h-7 w-7 rounded-lg bg-slate-900 text-white dark:bg-white dark:text-slate-900 font-bold text-xs">
                        #{stock.rank}
                      </span>
                      <div>
                        <h3 className="font-bold text-sm text-slate-900 dark:text-white leading-tight">
                          {stock.name}
                        </h3>
                        <span className="text-[11px] font-mono text-slate-500">
                          {stock.symbol} • {stock.exchange}
                        </span>
                      </div>
                    </div>
                    {getRankDeltaBadge(stock.rank_change, stock.rank_delta, stock.streak_days)}
                  </div>

                  {/* Price & Return Box */}
                  <div className="p-3 rounded-xl bg-slate-50 dark:bg-ink-700/50 mb-3 flex items-center justify-between">
                    <div>
                      <p className="text-[11px] text-slate-500">Current Price</p>
                      <p className="text-base font-bold text-slate-900 dark:text-white font-mono">
                        {fmtDec(stock.current_price)}
                      </p>
                    </div>
                    <div className="text-right">
                      <p className="text-[11px] text-slate-500 capitalize">
                        {selectedPeriod.replace('_', ' ')} Return
                      </p>
                      <p
                        className={`text-sm font-bold font-mono ${
                          (stock.selected_period_return || 0) >= 0 ? 'text-emerald-600' : 'text-rose-600'
                        }`}
                      >
                        {(stock.selected_period_return || 0) >= 0 ? '+' : ''}
                        {(stock.selected_period_return || 0).toFixed(1)}%
                      </p>
                    </div>
                  </div>

                  {/* Metrics Row */}
                  <div className="grid grid-cols-3 gap-2 text-center text-xs mb-3">
                    <div className="p-2 rounded-lg bg-slate-100/60 dark:bg-ink-800">
                      <p className="text-[10px] text-slate-400">Score</p>
                      <p className="font-bold text-brand-600">{stock.overall_performance_score}/100</p>
                    </div>
                    <div className="p-2 rounded-lg bg-slate-100/60 dark:bg-ink-800">
                      <p className="text-[10px] text-slate-400">Sector</p>
                      <p className="font-medium truncate">{stock.sector}</p>
                    </div>
                    <div className="p-2 rounded-lg bg-slate-100/60 dark:bg-ink-800">
                      <p className="text-[10px] text-slate-400">Risk</p>
                      <p
                        className={`font-semibold ${
                          stock.risk_level === 'Low'
                            ? 'text-emerald-600'
                            : stock.risk_level === 'Medium'
                            ? 'text-blue-600'
                            : 'text-amber-600'
                        }`}
                      >
                        {stock.risk_level}
                      </p>
                    </div>
                  </div>

                  {/* Why it ranked rationale */}
                  <div className="p-2.5 rounded-lg bg-brand-50/50 dark:bg-brand-950/20 border border-brand-100 dark:border-brand-900/40 text-[11px] text-slate-600 dark:text-slate-300 mb-3">
                    <span className="font-bold text-brand-700 dark:text-brand-400">Why it ranked: </span>
                    {stock.why_ranked}
                  </div>
                </div>

                <button
                  onClick={() => openStockModal(stock.symbol)}
                  className="btn-secondary w-full text-xs py-1.5 font-semibold mt-2 text-center"
                >
                  View Deep Dive Analysis →
                </button>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Personalized Suitability Matching Section */}
      {personalizedData && (
        <div className="card mb-8 border-brand-200/80 dark:border-brand-900/60 bg-gradient-to-br from-white via-slate-50/50 to-brand-50/20 dark:from-ink-800 dark:to-brand-950/20">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-4 border-b border-slate-100 dark:border-ink-700 pb-3">
            <div>
              <div className="flex items-center gap-2">
                <h2 className="font-bold text-base text-slate-900 dark:text-white">
                  Personalized Stock Opportunities
                </h2>
                <span className="px-2 py-0.5 rounded text-[11px] font-bold bg-brand-100 text-brand-700 dark:bg-brand-950 dark:text-brand-300">
                  Profile Compatibility
                </span>
              </div>
              <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
                Market leaders filtered and scored for your <strong>{personalizedData.user_profile_context.risk_tolerance}</strong> risk profile
              </p>
            </div>
            <span className="px-3 py-1 rounded-xl text-xs font-bold bg-white dark:bg-ink-700 border border-slate-200 dark:border-ink-600">
              Risk Profile: {personalizedData.user_profile_context.risk_tolerance}
            </span>
          </div>

          <div className="grid md:grid-cols-2 gap-4">
            {personalizedData.suitable_opportunities_for_user.stocks.slice(0, 4).map((item) => (
              <div
                key={item.symbol}
                className="p-3.5 rounded-xl bg-white dark:bg-ink-700/70 border border-slate-200/80 dark:border-ink-600 flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <div>
                      <h4 className="font-bold text-sm">{item.name}</h4>
                      <p className="text-xs text-slate-500 font-mono">{item.symbol} • {item.sector}</p>
                    </div>
                    <div className="text-right">
                      <span
                        className={`px-2 py-0.5 rounded text-[11px] font-bold ${
                          item.suitability_label.includes('High')
                            ? 'bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300'
                            : 'bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-300'
                        }`}
                      >
                        {item.suitability_label}
                      </span>
                      <p className="text-[10px] text-slate-400 mt-0.5">Match: {item.user_suitability_score}%</p>
                    </div>
                  </div>
                  <p className="text-xs text-slate-600 dark:text-slate-300 mt-2">
                    {item.reason}
                  </p>
                </div>
                <div className="flex items-center justify-between pt-2.5 mt-2.5 border-t border-slate-100 dark:border-ink-600 text-xs">
                  <span className="text-slate-500">1Y Return: <strong>+{item.return_1y}%</strong></span>
                  <button onClick={() => openStockModal(item.symbol)} className="text-brand-600 font-semibold hover:underline">
                    Analysis →
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Stock Deep Dive Modal */}
      {selectedSymbol && (
        <div className="fixed inset-0 z-50 bg-slate-900/60 backdrop-blur-sm flex items-center justify-center p-4 overflow-y-auto">
          <div className="bg-white dark:bg-ink-800 rounded-2xl max-w-3xl w-full max-h-[90vh] overflow-y-auto shadow-2xl border border-slate-200 dark:border-ink-700 p-6">
            <div className="flex items-start justify-between border-b border-slate-100 dark:border-ink-700 pb-4 mb-4">
              <div>
                <div className="flex items-center gap-2">
                  <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                    {analysisData?.name || selectedSymbol}
                  </h2>
                  <span className="px-2 py-0.5 rounded text-xs font-bold bg-brand-100 text-brand-700">
                    {analysisData?.symbol}
                  </span>
                </div>
                <p className="text-xs text-slate-500 mt-0.5">
                  {analysisData?.sector} • {analysisData?.industry} • {analysisData?.market_cap_category}
                </p>
              </div>
              <button
                onClick={closeModal}
                className="h-8 w-8 rounded-full bg-slate-100 dark:bg-ink-700 text-slate-500 hover:text-slate-900 flex items-center justify-center font-bold"
              >
                ✕
              </button>
            </div>

            {loadingModal ? (
              <div className="flex justify-center py-20">
                <div className="h-8 w-8 animate-spin rounded-full border-4 border-brand-500 border-t-transparent" />
              </div>
            ) : analysisData ? (
              <div className="space-y-6">
                {/* Key Price & Multi-Period Returns Grid */}
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                  <div className="p-3 rounded-xl bg-slate-50 dark:bg-ink-700">
                    <p className="text-[11px] text-slate-500">Current Price</p>
                    <p className="text-base font-bold font-mono">{fmtDec(analysisData.current_price)}</p>
                  </div>
                  <div className="p-3 rounded-xl bg-slate-50 dark:bg-ink-700">
                    <p className="text-[11px] text-slate-500">1-Month Return</p>
                    <p className="text-base font-bold font-mono text-emerald-600">
                      +{analysisData.returns.return_1m}%
                    </p>
                  </div>
                  <div className="p-3 rounded-xl bg-slate-50 dark:bg-ink-700">
                    <p className="text-[11px] text-slate-500">1-Year Return</p>
                    <p className="text-base font-bold font-mono text-emerald-600">
                      +{analysisData.returns.return_1y}%
                    </p>
                  </div>
                  <div className="p-3 rounded-xl bg-slate-50 dark:bg-ink-700">
                    <p className="text-[11px] text-slate-500">3Y CAGR</p>
                    <p className="text-base font-bold font-mono text-emerald-600">
                      +{analysisData.returns.cagr_3y}%
                    </p>
                  </div>
                </div>

                {/* Price History Chart */}
                {historyData.length > 0 && (
                  <div>
                    <h3 className="font-bold text-sm mb-2">Price Movement History</h3>
                    <div className="h-56 bg-slate-50 dark:bg-ink-700/30 rounded-xl p-2 border border-slate-100 dark:border-ink-700">
                      <ResponsiveContainer width="100%" height="100%">
                        <AreaChart data={historyData}>
                          <defs>
                            <linearGradient id="priceGrad" x1="0" y1="0" x2="0" y2="1">
                              <stop offset="5%" stopColor="#20ab6d" stopOpacity={0.4} />
                              <stop offset="95%" stopColor="#20ab6d" stopOpacity={0.0} />
                            </linearGradient>
                          </defs>
                          <CartesianGrid strokeDasharray="3 3" opacity={0.3} />
                          <XAxis dataKey="date" tick={{ fontSize: 10 }} />
                          <YAxis domain={['auto', 'auto']} tick={{ fontSize: 10 }} tickFormatter={(v) => `₹${v}`} />
                          <Tooltip formatter={(v: number) => [`₹${v}`, 'Close Price']} />
                          <Area type="monotone" dataKey="close" stroke="#20ab6d" strokeWidth={2} fill="url(#priceGrad)" />
                        </AreaChart>
                      </ResponsiveContainer>
                    </div>
                  </div>
                )}

                {/* Fundamentals & Technicals Split */}
                <div className="grid md:grid-cols-2 gap-4">
                  {/* Fundamentals */}
                  <div className="p-4 rounded-xl border border-slate-200 dark:border-ink-700">
                    <h3 className="font-bold text-sm mb-3">Fundamental Metrics</h3>
                    <div className="space-y-2 text-xs">
                      <div className="flex justify-between py-1 border-b border-slate-100 dark:border-ink-700">
                        <span className="text-slate-500">P/E Ratio</span>
                        <span className="font-bold">{analysisData.fundamentals.pe_ratio}x</span>
                      </div>
                      <div className="flex justify-between py-1 border-b border-slate-100 dark:border-ink-700">
                        <span className="text-slate-500">P/B Ratio</span>
                        <span className="font-bold">{analysisData.fundamentals.pb_ratio}x</span>
                      </div>
                      <div className="flex justify-between py-1 border-b border-slate-100 dark:border-ink-700">
                        <span className="text-slate-500">ROE %</span>
                        <span className="font-bold text-emerald-600">{analysisData.fundamentals.roe_pct}%</span>
                      </div>
                      <div className="flex justify-between py-1 border-b border-slate-100 dark:border-ink-700">
                        <span className="text-slate-500">Debt-to-Equity</span>
                        <span className="font-bold">{analysisData.fundamentals.debt_to_equity}</span>
                      </div>
                      <div className="flex justify-between py-1">
                        <span className="text-slate-500">Profit Growth YoY</span>
                        <span className="font-bold text-emerald-600">+{analysisData.fundamentals.profit_growth_pct}%</span>
                      </div>
                    </div>
                  </div>

                  {/* Technicals */}
                  <div className="p-4 rounded-xl border border-slate-200 dark:border-ink-700">
                    <div className="flex items-center justify-between mb-3">
                      <h3 className="font-bold text-sm">Technical Indicators</h3>
                      <span className="px-2 py-0.5 rounded text-[11px] font-bold bg-emerald-100 text-emerald-800">
                        {analysisData.technicals.technical_stance}
                      </span>
                    </div>
                    <div className="space-y-2 text-xs">
                      <div className="flex justify-between py-1 border-b border-slate-100 dark:border-ink-700">
                        <span className="text-slate-500">RSI (14)</span>
                        <span className="font-bold">{analysisData.technicals.rsi_14}</span>
                      </div>
                      <div className="flex justify-between py-1 border-b border-slate-100 dark:border-ink-700">
                        <span className="text-slate-500">SMA (20)</span>
                        <span className="font-bold">₹{analysisData.technicals.sma_20 || '—'}</span>
                      </div>
                      <div className="flex justify-between py-1 border-b border-slate-100 dark:border-ink-700">
                        <span className="text-slate-500">SMA (200)</span>
                        <span className="font-bold">₹{analysisData.technicals.sma_200 || '—'}</span>
                      </div>
                      <div className="flex justify-between py-1">
                        <span className="text-slate-500">Beta</span>
                        <span className="font-bold">{analysisData.risk_metrics.beta}</span>
                      </div>
                    </div>
                  </div>
                </div>

                {/* News & Sector Sentiment */}
                {stockNews && (
                  <div className="p-4 rounded-xl bg-slate-50 dark:bg-ink-700/50 border border-slate-200/70 dark:border-ink-600">
                    <h3 className="font-bold text-sm mb-2">Connected News & Sentiment</h3>
                    <div className="space-y-2 text-xs">
                      {stockNews.articles?.map((a: any, i: number) => (
                        <div key={i} className="p-2.5 rounded-lg bg-white dark:bg-ink-800 border border-slate-200/50 dark:border-ink-700">
                          <div className="flex items-center justify-between gap-2 mb-1">
                            <span className="font-bold text-slate-800 dark:text-slate-200">{a.headline}</span>
                            <span className="px-1.5 py-0.5 rounded text-[10px] bg-emerald-100 text-emerald-800 shrink-0">{a.sentiment}</span>
                          </div>
                          <p className="text-slate-500 text-[11px]">{a.summary}</p>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            ) : null}
          </div>
        </div>
      )}
    </AppLayout>
  )
}

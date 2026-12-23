import React, { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer,
  BarChart, Bar, Cell, ReferenceLine
} from 'recharts'
import AppLayout from '../components/AppLayout'
import { marketIntelligenceApi } from '../services/api'
import type { MarketContext, SectorSentimentItem, SentimentHistoryItem, PortfolioNewsImpactItem } from '../types'

export default function MarketIntelligence() {
  const [context, setContext] = useState<MarketContext | null>(null)
  const [history, setHistory] = useState<SentimentHistoryItem[]>([])
  const [sectors, setSectors] = useState<SectorSentimentItem[]>([])
  const [portfolioImpacts, setPortfolioImpacts] = useState<PortfolioNewsImpactItem[]>([])
  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const loadData = async () => {
    try {
      setLoading(true)
      setError(null)
      const [overviewData, historyData, sectorsData, impactData] = await Promise.all([
        marketIntelligenceApi.getOverview(),
        marketIntelligenceApi.getSentimentHistory(14),
        marketIntelligenceApi.getSectors(),
        marketIntelligenceApi.getPortfolioImpact().catch(() => ({ portfolio_impacts: [] })),
      ])

      setContext(overviewData)
      setHistory(historyData.history || [])
      setSectors(sectorsData.sectors || [])
      setPortfolioImpacts(impactData.portfolio_impacts || [])
    } catch (err: any) {
      console.error('Failed to load market intelligence:', err)
      setError('Unable to load real-time market data. Displaying standard fallback context.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadData()
  }, [])

  const handleRefresh = async () => {
    try {
      setRefreshing(true)
      await marketIntelligenceApi.refresh()
      await loadData()
    } catch (err) {
      console.error('Failed to refresh data:', err)
    } finally {
      setRefreshing(false)
    }
  }

  const getSentimentColor = (sentiment: string = '', score: number = 0) => {
    if (score >= 0.2 || sentiment.toLowerCase().includes('bullish') || sentiment.toLowerCase().includes('positive')) {
      return 'text-emerald-600 dark:text-emerald-400 bg-emerald-50 dark:bg-emerald-950/40 border-emerald-200 dark:border-emerald-800'
    }
    if (score <= -0.2 || sentiment.toLowerCase().includes('bearish') || sentiment.toLowerCase().includes('negative')) {
      return 'text-rose-600 dark:text-rose-400 bg-rose-50 dark:bg-rose-950/40 border-rose-200 dark:border-rose-800'
    }
    return 'text-amber-600 dark:text-amber-400 bg-amber-50 dark:bg-amber-950/40 border-amber-200 dark:border-amber-800'
  }

  const getRegimeBadgeColor = (regime: string = '') => {
    const r = regime.toLowerCase()
    if (r.includes('strong bullish') || r.includes('bullish')) {
      return 'bg-emerald-500 text-white shadow-emerald-500/30'
    }
    if (r.includes('bearish')) {
      return 'bg-rose-500 text-white shadow-rose-500/30'
    }
    if (r.includes('volatility')) {
      return 'bg-violet-600 text-white shadow-violet-500/30'
    }
    return 'bg-brand-600 text-white shadow-brand-500/30'
  }

  const getRiskBadgeColor = (risk: string = '') => {
    const r = risk.toLowerCase()
    if (r === 'low') return 'bg-emerald-100 text-emerald-800 dark:bg-emerald-900/60 dark:text-emerald-300'
    if (r === 'medium') return 'bg-amber-100 text-amber-800 dark:bg-amber-900/60 dark:text-amber-300'
    return 'bg-rose-100 text-rose-800 dark:bg-rose-900/60 dark:text-rose-300'
  }

  const CustomSentimentHistoryTooltip = ({ active, payload, label }: any) => {
    if (!active || !payload || !payload.length) return null
    const val = Number(payload[0]?.value ?? 0)
    const isPos = val >= 0
    return (
      <div className="rounded-xl border border-slate-700 bg-slate-900 px-3.5 py-2.5 shadow-2xl backdrop-blur-md text-xs text-white">
        <p className="font-semibold text-slate-300 text-[11px] mb-1.5">{label}</p>
        <div className="flex items-center gap-2">
          <span className="text-slate-300">Market Sentiment:</span>
          <span className={`font-mono font-bold text-sm ${isPos ? 'text-emerald-400' : 'text-rose-400'}`}>
            {isPos ? `+${val.toFixed(2)}` : val.toFixed(2)}
          </span>
        </div>
      </div>
    )
  }

  const CustomSectorTooltip = ({ active, payload, label }: any) => {
    if (!active || !payload || !payload.length) return null
    const data = payload[0]?.payload || {}
    const score = Number(data.sentiment_score ?? payload[0]?.value ?? 0)
    const isPos = score >= 0
    return (
      <div className="rounded-xl border border-slate-700 bg-slate-900 px-4 py-3 shadow-2xl backdrop-blur-md text-xs text-white">
        <p className="font-bold text-white text-sm mb-1.5">{data.sector_name || label}</p>
        <div className="flex items-center gap-2 mb-1">
          <span className="text-slate-300">Sector Score:</span>
          <span className={`font-mono font-bold text-sm ${isPos ? 'text-emerald-400' : 'text-rose-400'}`}>
            {isPos ? `+${score.toFixed(2)}` : score.toFixed(2)}
          </span>
        </div>
        {data.sentiment_label && (
          <div className="text-[11px] text-slate-400">
            Sentiment:{' '}
            <span className="capitalize font-semibold text-slate-200">{data.sentiment_label}</span>
          </div>
        )}
      </div>
    )
  }

  return (
    <AppLayout>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
                Market Intelligence & Macro Insights
              </h1>
              <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-100 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800">
                <span className="h-1.5 w-1.5 rounded-full bg-emerald-500 animate-pulse" />
                Live Feed
              </span>
            </div>
            <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
              Real-time macroeconomic regime, news sentiment, and sector momentum as tactical context.
            </p>
          </div>

          <div className="flex items-center gap-3">
            <Link
              to="/market-news"
              className="px-4 py-2 text-sm font-medium rounded-xl border border-slate-200 dark:border-ink-700 bg-white dark:bg-ink-800 text-slate-700 dark:text-slate-200 hover:bg-slate-50 dark:hover:bg-ink-700 transition"
            >
              📰 Open News Feed
            </Link>
            <button
              onClick={handleRefresh}
              disabled={refreshing || loading}
              className="inline-flex items-center gap-2 px-4 py-2 text-sm font-medium rounded-xl bg-brand-600 hover:bg-brand-700 text-white shadow-sm transition disabled:opacity-50"
            >
              <span className={refreshing ? 'animate-spin' : ''}>🔄</span>
              {refreshing ? 'Refreshing...' : 'Refresh Live Data'}
            </button>
          </div>
        </div>

        {/* Strategic Rule Alert */}
        <div className="rounded-2xl p-4 border border-brand-200 dark:border-brand-900/60 bg-gradient-to-r from-brand-50/70 via-white to-brand-50/40 dark:from-brand-950/40 dark:via-ink-800 dark:to-brand-950/20 shadow-sm">
          <div className="flex items-start gap-3">
            <div className="text-xl">🛡️</div>
            <div>
              <h3 className="text-sm font-bold text-brand-900 dark:text-brand-300">
                Strategic Allocation Primacy Principle
              </h3>
              <p className="text-xs text-slate-600 dark:text-slate-300 mt-0.5 leading-relaxed">
                Market intelligence provides <strong>tactical awareness</strong> (e.g. execution discipline, rupee-cost averaging) and does <strong>not</strong> alter your fundamental long-term strategic asset allocation based on your age, risk tolerance, and retirement timeline.
              </p>
            </div>
          </div>
        </div>

        {error && (
          <div className="p-3.5 rounded-xl bg-amber-50 dark:bg-amber-950/30 border border-amber-200 dark:border-amber-800 text-xs text-amber-700 dark:text-amber-300">
            ℹ️ {error}
          </div>
        )}

        {/* Top KPI Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {/* Sentiment Gauge Card */}
          <div className="card p-5 relative overflow-hidden">
            <div className="text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400">
              Overall Market Sentiment
            </div>
            <div className="mt-2 flex items-baseline justify-between">
              <div className="text-2xl font-bold text-slate-900 dark:text-white">
                {context?.overall_sentiment || 'Cautiously Positive'}
              </div>
              <span className={`px-2.5 py-1 rounded-lg text-xs font-bold border ${getSentimentColor(context?.overall_sentiment, context?.sentiment_score)}`}>
                {context ? (context.sentiment_score > 0 ? `+${context.sentiment_score.toFixed(2)}` : context.sentiment_score.toFixed(2)) : '+0.28'}
              </span>
            </div>
            <div className="mt-4">
              <div className="flex justify-between text-xs text-slate-400 mb-1">
                <span>Bearish (-1.0)</span>
                <span>Neutral (0.0)</span>
                <span>Bullish (+1.0)</span>
              </div>
              <div className="w-full bg-slate-100 dark:bg-ink-700 h-2.5 rounded-full overflow-hidden relative">
                <div
                  className="h-full bg-gradient-to-r from-rose-500 via-amber-400 to-emerald-500 rounded-full transition-all duration-700"
                  style={{
                    width: `${Math.min(100, Math.max(0, (((context?.sentiment_score || 0.28) + 1.0) / 2.0) * 100))}%`
                  }}
                />
              </div>
            </div>
            <p className="text-xs text-slate-500 dark:text-slate-400 mt-2">
              Confidence score: {Math.round((context?.confidence || 0.78) * 100)}% based on verified financial news feeds.
            </p>
          </div>

          {/* Market Regime Card */}
          <div className="card p-5">
            <div className="text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400">
              Current Market Regime
            </div>
            <div className="mt-2 flex items-center gap-3">
              <span className={`px-3 py-1.5 rounded-xl text-sm font-bold shadow-sm ${getRegimeBadgeColor(context?.market_regime)}`}>
                {context?.market_regime || 'Cautiously Bullish'}
              </span>
            </div>
            <p className="text-xs text-slate-600 dark:text-slate-300 mt-4 leading-relaxed">
              Domestic growth indicators and institutional SIP inflows offer strong baseline support despite global interest rate variations.
            </p>
          </div>

          {/* Market Risk Level Card */}
          <div className="card p-5">
            <div className="text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400">
              Macro Risk Assessment
            </div>
            <div className="mt-2 flex items-center justify-between">
              <span className={`px-3 py-1 rounded-lg text-sm font-bold ${getRiskBadgeColor(context?.market_risk_level)}`}>
                {context?.market_risk_level || 'Medium'} Risk Level
              </span>
              <span className="text-xs text-slate-400">Pacing: Systematic SIP</span>
            </div>
            <p className="text-xs text-slate-600 dark:text-slate-300 mt-4 leading-relaxed">
              Recommended approach: Avoid timing attempts or lump-sum reactions. Maintain phased dollar/rupee-cost averaging.
            </p>
          </div>
        </div>

        {/* Live Economic Indicators Ticker */}
        {(() => {
          const cpi = context?.economic_indicators?.cpi_inflation
          const gdp = context?.economic_indicators?.gdp_growth
          const repo = context?.economic_indicators?.rbi_repo_rate
          const yield10y = context?.economic_indicators?.india_10y_yield
          const niftyIdx = context?.market_indices?.find(
            (i) => i.symbol === '^NSEI' || i.name.toLowerCase().includes('nifty 50')
          )
          const goldIdx = context?.market_indices?.find(
            (i) => i.symbol === 'GOLD' || i.name.toLowerCase().includes('gold')
          )

          const fmtChange = (pct?: number) => {
            if (pct === undefined || pct === null) return 'Live'
            return `${pct >= 0 ? '+' : ''}${pct.toFixed(2)}% Daily`
          }

          return (
            <div className="card p-4">
              <div className="flex items-center justify-between mb-3 border-b border-slate-100 dark:border-ink-700 pb-2">
                <h2 className="text-xs font-bold uppercase tracking-wider text-slate-600 dark:text-slate-300 flex items-center gap-1.5">
                  <span>📊</span> Key Macro Indicators &amp; Indices Snapshot
                </h2>
                <span className="text-xs text-slate-400">
                  {context?.is_live ? 'Live Benchmarks' : 'Fallback Benchmarks'}
                </span>
              </div>
              <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
                <div className="p-3 rounded-xl bg-slate-50 dark:bg-ink-700/60 border border-slate-200/60 dark:border-ink-600">
                  <div className="text-xs text-slate-500 dark:text-slate-400">CPI Inflation</div>
                  <div className="text-lg font-bold text-slate-900 dark:text-white mt-0.5">
                    {cpi?.value !== undefined ? `${cpi.value}%` : '—'}
                  </div>
                  <div className="text-[10px] text-emerald-600 dark:text-emerald-400 font-medium">
                    {cpi?.status || 'Live'}{cpi?.period ? ` · ${cpi.period}` : ''}
                  </div>
                </div>

                <div className="p-3 rounded-xl bg-slate-50 dark:bg-ink-700/60 border border-slate-200/60 dark:border-ink-600">
                  <div className="text-xs text-slate-500 dark:text-slate-400">GDP Growth</div>
                  <div className="text-lg font-bold text-slate-900 dark:text-white mt-0.5">
                    {gdp?.value !== undefined ? `${gdp.value}%` : '—'}
                  </div>
                  <div className="text-[10px] text-emerald-600 dark:text-emerald-400 font-medium">
                    {gdp?.status || 'Live'}{gdp?.period ? ` · ${gdp.period}` : ''}
                  </div>
                </div>

                <div className="p-3 rounded-xl bg-slate-50 dark:bg-ink-700/60 border border-slate-200/60 dark:border-ink-600">
                  <div className="text-xs text-slate-500 dark:text-slate-400">RBI Repo Rate</div>
                  <div className="text-lg font-bold text-slate-900 dark:text-white mt-0.5">
                    {repo?.value !== undefined ? `${repo.value}%` : '—'}
                  </div>
                  <div className="text-[10px] text-slate-500 dark:text-slate-400 font-medium">
                    {repo?.status || 'Live'}{repo?.period ? ` · ${repo.period}` : ''}
                  </div>
                </div>

                <div className="p-3 rounded-xl bg-slate-50 dark:bg-ink-700/60 border border-slate-200/60 dark:border-ink-600">
                  <div className="text-xs text-slate-500 dark:text-slate-400">India 10Y Yield</div>
                  <div className="text-lg font-bold text-slate-900 dark:text-white mt-0.5">
                    {yield10y?.value !== undefined ? `${yield10y.value}%` : '—'}
                  </div>
                  <div className="text-[10px] text-emerald-600 dark:text-emerald-400 font-medium">
                    {yield10y?.period || yield10y?.status || 'Live G-Sec'}
                  </div>
                </div>

                <div className="p-3 rounded-xl bg-slate-50 dark:bg-ink-700/60 border border-slate-200/60 dark:border-ink-600">
                  <div className="text-xs text-slate-500 dark:text-slate-400">Nifty 50</div>
                  <div className="text-lg font-bold text-slate-900 dark:text-white mt-0.5">
                    {niftyIdx?.value !== undefined
                      ? niftyIdx.value.toLocaleString('en-IN', { maximumFractionDigits: 2 })
                      : '—'}
                  </div>
                  <div
                    className={`text-[10px] font-medium ${
                      (niftyIdx?.change_pct ?? 0) >= 0
                        ? 'text-emerald-600 dark:text-emerald-400'
                        : 'text-rose-600 dark:text-rose-400'
                    }`}
                  >
                    {fmtChange(niftyIdx?.change_pct)}
                  </div>
                </div>

                <div className="p-3 rounded-xl bg-slate-50 dark:bg-ink-700/60 border border-slate-200/60 dark:border-ink-600">
                  <div className="text-xs text-slate-500 dark:text-slate-400">Gold (10g INR)</div>
                  <div className="text-lg font-bold text-slate-900 dark:text-white mt-0.5">
                    {goldIdx?.value !== undefined
                      ? `₹${Math.round(goldIdx.value).toLocaleString('en-IN')}`
                      : '—'}
                  </div>
                  <div
                    className={`text-[10px] font-medium ${
                      (goldIdx?.change_pct ?? 0) >= 0
                        ? 'text-emerald-600 dark:text-emerald-400'
                        : 'text-rose-600 dark:text-rose-400'
                    }`}
                  >
                    {fmtChange(goldIdx?.change_pct)}
                  </div>
                </div>
              </div>
            </div>
          )
        })()}

        {/* Macro Factors & Sentiment Timeline Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          {/* Positive vs Negative Factors */}
          <div className="lg:col-span-5 card p-5 space-y-4">
            <h2 className="text-base font-bold text-slate-900 dark:text-white flex items-center gap-2">
              <span>⚖️</span> Macro Tailwinds & Watchpoints
            </h2>

            <div>
              <div className="text-xs font-semibold text-emerald-700 dark:text-emerald-400 uppercase tracking-wider mb-2 flex items-center gap-1.5">
                <span>✅</span> Positive Factors
              </div>
              <ul className="space-y-2">
                {(context?.positive_factors || ['Strong GDP Growth (7.2%)', 'Multi-Decade Low Banking NPAs', 'Record Monthly Retail SIP Inflows', 'Moderate CPI Inflation']).map((factor, idx) => (
                  <li key={idx} className="text-xs text-slate-700 dark:text-slate-300 flex items-start gap-2 bg-emerald-50/60 dark:bg-emerald-950/20 p-2 rounded-lg border border-emerald-100 dark:border-emerald-900/40">
                    <span className="text-emerald-500 font-bold">•</span>
                    <span>{factor}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div className="pt-2 border-t border-slate-100 dark:border-ink-700">
              <div className="text-xs font-semibold text-rose-700 dark:text-rose-400 uppercase tracking-wider mb-2 flex items-center gap-1.5">
                <span>⚠️</span> Risks & Watchpoints
              </div>
              <ul className="space-y-2">
                {(context?.negative_factors || ['Global Interest Rate Uncertainty', 'Geopolitical Oil Shipping Sensitivity']).map((risk, idx) => (
                  <li key={idx} className="text-xs text-slate-700 dark:text-slate-300 flex items-start gap-2 bg-rose-50/60 dark:bg-rose-950/20 p-2 rounded-lg border border-rose-100 dark:border-rose-900/40">
                    <span className="text-rose-500 font-bold">•</span>
                    <span>{risk}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>

          {/* Historical Sentiment Timeline Chart */}
          <div className="lg:col-span-7 card p-5">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h2 className="text-base font-bold text-slate-900 dark:text-white flex items-center gap-2">
                  <span>📈</span> Sentiment Trend (14-Day Trajectory)
                </h2>
                <p className="text-xs text-slate-500 dark:text-slate-400">
                  Aggregated financial news sentiment score (-1.0 to +1.0)
                </p>
              </div>
              <span className="text-xs font-medium px-2.5 py-1 rounded-md bg-slate-100 dark:bg-ink-700 text-slate-600 dark:text-slate-300">
                14 Days
              </span>
            </div>

            <div className="h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={history} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                  <defs>
                    <linearGradient id="sentimentGradient" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#10b981" stopOpacity={0.4} />
                      <stop offset="95%" stopColor="#10b981" stopOpacity={0.0} />
                    </linearGradient>
                  </defs>
                  <XAxis dataKey="date" tick={{ fontSize: 11, fill: '#94a3b8' }} />
                  <YAxis domain={[-0.5, 0.8]} tick={{ fontSize: 11, fill: '#94a3b8' }} />
                  <Tooltip content={<CustomSentimentHistoryTooltip />} />
                  <ReferenceLine y={0} stroke="#94a3b8" strokeDasharray="3 3" />
                  <Area
                    type="monotone"
                    dataKey="sentiment_score"
                    stroke="#10b981"
                    strokeWidth={2.5}
                    fillOpacity={1}
                    fill="url(#sentimentGradient)"
                  />
                </AreaChart>
              </ResponsiveContainer>
            </div>
            <div className="flex justify-between items-center text-xs text-slate-400 mt-2 px-2">
              <span>Downtrend Risk Band (&lt; 0.0)</span>
              <span>Baseline (0.0)</span>
              <span>Positive Expansion (&gt; +0.2)</span>
            </div>
          </div>
        </div>

        {/* Sector Sentiment Dynamics */}
        <div className="card p-5">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-4">
            <div>
              <h2 className="text-base font-bold text-slate-900 dark:text-white flex items-center gap-2">
                <span>🏢</span> Industry Sector Sentiment Dynamics
              </h2>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                Comparative sentiment score across major Indian sectors
              </p>
            </div>
          </div>

          <div className="h-56 w-full mb-6">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={sectors} margin={{ top: 10, right: 10, left: -20, bottom: 25 }}>
                <XAxis
                  dataKey="sector_name"
                  tick={{ fontSize: 11, fill: '#94a3b8' }}
                  angle={-25}
                  textAnchor="end"
                />
                <YAxis domain={[-0.4, 0.6]} tick={{ fontSize: 11, fill: '#94a3b8' }} />
                <Tooltip content={<CustomSectorTooltip />} />
                <ReferenceLine y={0} stroke="#cbd5e1" />
                <Bar dataKey="sentiment_score" radius={[6, 6, 0, 0]}>
                  {sectors.map((entry, index) => (
                    <Cell
                      key={`cell-${index}`}
                      fill={entry.sentiment_score >= 0.25 ? '#10b981' : entry.sentiment_score >= 0.1 ? '#3b82f6' : entry.sentiment_score <= -0.1 ? '#f43f5e' : '#f59e0b'}
                    />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>

          {/* Sector Details Grid */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
            {sectors.slice(0, 6).map((sec) => (
              <div key={sec.sector_name} className="p-3.5 rounded-xl border border-slate-200 dark:border-ink-700 bg-slate-50/50 dark:bg-ink-800">
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-sm text-slate-800 dark:text-slate-200">{sec.sector_name}</span>
                  <span className={`text-xs px-2 py-0.5 rounded-md font-bold ${getSentimentColor(sec.sentiment_label, sec.sentiment_score)}`}>
                    {sec.sentiment_score > 0 ? `+${sec.sentiment_score.toFixed(2)}` : sec.sentiment_score.toFixed(2)}
                  </span>
                </div>
                <div className="mt-2 space-y-1">
                  {sec.top_drivers.slice(0, 2).map((driver, dIdx) => (
                    <div key={dIdx} className="text-[11px] text-slate-600 dark:text-slate-400 flex items-start gap-1.5">
                      <span className="text-brand-500 font-bold">•</span>
                      <span className="line-clamp-1">{driver}</span>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Personalized Portfolio News Impact */}
        {portfolioImpacts.length > 0 && (
          <div className="card p-5">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h2 className="text-base font-bold text-slate-900 dark:text-white flex items-center gap-2">
                  <span>🎯</span> Personalized Portfolio News Impact
                </h2>
                <p className="text-xs text-slate-500 dark:text-slate-400">
                  How high-importance market headlines relate to your specific asset classes and holdings
                </p>
              </div>
              <span className="text-xs px-2.5 py-1 rounded-md bg-brand-50 dark:bg-brand-950 text-brand-700 dark:text-brand-300 font-medium">
                Educational Context
              </span>
            </div>

            <div className="space-y-3">
              {portfolioImpacts.map((impact, idx) => (
                <div
                  key={idx}
                  className="p-4 rounded-xl border border-slate-200 dark:border-ink-700 bg-white dark:bg-ink-800/80 hover:border-slate-300 dark:hover:border-ink-600 transition"
                >
                  <div className="flex flex-wrap items-center justify-between gap-2 mb-2">
                    <div className="flex items-center gap-2 flex-wrap">
                      {impact.affected_assets.map((asset) => (
                        <span
                          key={asset}
                          className="px-2.5 py-0.5 rounded-md text-xs font-semibold bg-slate-100 dark:bg-ink-700 text-slate-700 dark:text-slate-300"
                        >
                          {asset}
                        </span>
                      ))}
                      <span
                        className={`px-2 py-0.5 rounded-md text-xs font-bold ${
                          impact.impact_direction === 'positive'
                            ? 'bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300'
                            : impact.impact_direction === 'negative'
                            ? 'bg-rose-100 text-rose-800 dark:bg-rose-950 dark:text-rose-300'
                            : 'bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-300'
                        }`}
                      >
                        {impact.impact_direction.toUpperCase()} DIRECTION
                      </span>
                    </div>
                    <span className="text-xs font-medium text-slate-400">
                      Relevance: <strong className="text-slate-700 dark:text-slate-200">{impact.portfolio_relevance}</strong>
                    </span>
                  </div>

                  <h4 className="text-sm font-semibold text-slate-900 dark:text-white leading-snug">
                    {impact.headline}
                  </h4>
                  <p className="text-xs text-slate-600 dark:text-slate-300 mt-2 leading-relaxed bg-slate-50 dark:bg-ink-700/50 p-2.5 rounded-lg border border-slate-100 dark:border-ink-700">
                    💡 <em>Analysis:</em> {impact.explanation}
                  </p>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Latest Important Headlines & Direct Links */}
        <div className="card p-5">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h2 className="text-base font-bold text-slate-900 dark:text-white flex items-center gap-2">
                <span>📰</span> Key Market Developments
              </h2>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                Top high-importance macroeconomic announcements
              </p>
            </div>
            <Link
              to="/market-news"
              className="text-xs font-semibold text-brand-600 dark:text-brand-400 hover:underline"
            >
              View Full News Feed →
            </Link>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {(context?.important_news || []).slice(0, 4).map((news) => (
              <div
                key={news.id}
                className="p-4 rounded-xl border border-slate-200 dark:border-ink-700 bg-slate-50/50 dark:bg-ink-800 hover:border-brand-300 dark:hover:border-brand-700 transition"
              >
                <div className="flex items-center justify-between gap-2 mb-2">
                  <span className="text-xs font-semibold text-brand-600 dark:text-brand-400 bg-brand-50 dark:bg-brand-950 px-2 py-0.5 rounded">
                    {news.category}
                  </span>
                  <span className="text-[11px] text-slate-400 font-medium">{news.source}</span>
                </div>
                <h4 className="text-sm font-bold text-slate-900 dark:text-white leading-snug">
                  {news.headline}
                </h4>
                <p className="text-xs text-slate-600 dark:text-slate-300 mt-2 line-clamp-2 leading-relaxed">
                  {news.summary}
                </p>
                {news.url && (
                  <div className="mt-3">
                    <a
                      href={news.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-xs font-medium text-brand-600 dark:text-brand-400 hover:underline inline-flex items-center gap-1"
                    >
                      Read official source ↗
                    </a>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      </div>
    </AppLayout>
  )
}

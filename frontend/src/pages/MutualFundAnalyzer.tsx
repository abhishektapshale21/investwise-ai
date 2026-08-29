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
import { mutualFundsApi, marketAnalyzerApi } from '../services/api'
import type {
  MutualFundRankingItem,
  MutualFundComparisonItem,
  PersonalizedMarketAnalysis,
} from '../types'

const fmt = (n: number) => `₹${Math.round(n).toLocaleString('en-IN')}`
const fmtDec = (n: number) => `₹${n.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`

const PERIOD_OPTIONS = [
  { id: 'overall', label: 'Overall Best' },
  { id: 'most_consistent', label: 'Most Consistent' },
  { id: '1m', label: '1 Month' },
  { id: '3m', label: '3 Months' },
  { id: '6m', label: '6 Months' },
  { id: '1y', label: '1 Year' },
  { id: '3y', label: '3 Years CAGR' },
  { id: '5y', label: '5 Years CAGR' },
  { id: 'best_risk_adjusted', label: 'Best Risk-Adjusted' },
]

const CATEGORY_OPTIONS = [
  { id: 'all', label: 'All Categories' },
  { id: 'Large Cap', label: 'Large Cap' },
  { id: 'Mid Cap', label: 'Mid Cap' },
  { id: 'Small Cap', label: 'Small Cap' },
  { id: 'Flexi Cap', label: 'Flexi Cap' },
  { id: 'Index Fund', label: 'Index Funds' },
  { id: 'ELSS', label: 'ELSS Tax Saver' },
  { id: 'Hybrid', label: 'Hybrid' },
  { id: 'Debt', label: 'Debt' },
]

export default function MutualFundAnalyzer() {
  const [selectedPeriod, setSelectedPeriod] = useState('overall')
  const [selectedCategory, setSelectedCategory] = useState('all')
  const [rankings, setRankings] = useState<MutualFundRankingItem[]>([])
  const [loading, setLoading] = useState(true)
  const [refreshing, setRefreshing] = useState(false)
  const [lastUpdated, setLastUpdated] = useState<string>('')

  // Comparison State
  const [compareList, setCompareList] = useState<string[]>([])
  const [comparisonResults, setComparisonResults] = useState<MutualFundComparisonItem[]>([])
  const [loadingCompare, setLoadingCompare] = useState(false)
  const [showCompareModal, setShowCompareModal] = useState(false)

  // Fund Detail Modal
  const [selectedScheme, setSelectedScheme] = useState<string | null>(null)
  const [fundDetail, setFundDetail] = useState<any>(null)
  const [navHistory, setNavHistory] = useState<any[]>([])
  const [fundNews, setFundNews] = useState<any>(null)
  const [loadingModal, setLoadingModal] = useState(false)

  // Personalized suitability data
  const [personalizedData, setPersonalizedData] = useState<PersonalizedMarketAnalysis | null>(null)

  const loadRankings = async (period: string, cat: string) => {
    setLoading(true)
    try {
      const data = await mutualFundsApi.getTop5(period, cat === 'all' ? 'all' : cat, 5)
      setRankings(data.rankings || [])
    } catch (err) {
      console.error('Failed to load MF rankings:', err)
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
    loadRankings(selectedPeriod, selectedCategory)
  }, [selectedPeriod, selectedCategory])

  useEffect(() => {
    loadStatusAndPersonalized()
  }, [])

  const handleRefresh = async () => {
    setRefreshing(true)
    try {
      await marketAnalyzerApi.refresh()
      await loadRankings(selectedPeriod, selectedCategory)
      await loadStatusAndPersonalized()
    } catch (err) {
      console.error('Refresh error:', err)
    } finally {
      setRefreshing(false)
    }
  }

  const toggleCompare = (code: string) => {
    if (compareList.includes(code)) {
      setCompareList(compareList.filter((c) => c !== code))
    } else {
      if (compareList.length >= 3) {
        alert('You can compare up to 3 mutual funds at a time.')
        return
      }
      setCompareList([...compareList, code])
    }
  }

  const handleRunCompare = async () => {
    if (compareList.length === 0) return
    setLoadingCompare(true)
    setShowCompareModal(true)
    try {
      const res = await mutualFundsApi.compare(compareList)
      setComparisonResults(res.funds || [])
    } catch (err) {
      console.error('Compare failed:', err)
    } finally {
      setLoadingCompare(false)
    }
  }

  const openFundModal = async (code: string) => {
    setSelectedScheme(code)
    setLoadingModal(true)
    try {
      const [analysis, hist, news] = await Promise.all([
        mutualFundsApi.getAnalysis(code),
        mutualFundsApi.getHistory(code, 180),
        mutualFundsApi.getNews(code),
      ])
      setFundDetail(analysis)
      setNavHistory(hist.nav_history || [])
      setFundNews(news)
    } catch (err) {
      console.error('Failed to load fund details:', err)
    } finally {
      setLoadingModal(false)
    }
  }

  const closeFundModal = () => {
    setSelectedScheme(null)
    setFundDetail(null)
    setNavHistory([])
    setFundNews(null)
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
              Mutual Fund Performance & Consistency Analyzer
            </h1>
            <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-brand-100 text-brand-800 dark:bg-brand-950 dark:text-brand-300">
              Direct & Growth Plans
            </span>
          </div>
          <p className="text-sm text-slate-500 dark:text-slate-400 mt-1">
            Evaluates multi-year consistency, risk-adjusted Sharpe performance, and drawdown control strictly within category peers.
            {lastUpdated && <span> Last updated: <strong>{lastUpdated} IST</strong></span>}
          </p>
        </div>

        <div className="flex items-center gap-2 self-start md:self-auto">
          {compareList.length > 0 && (
            <button
              onClick={handleRunCompare}
              className="btn-primary text-xs py-2 px-3.5 flex items-center gap-1.5 shadow-sm"
            >
              <span>⚖️ Compare ({compareList.length}/3)</span>
            </button>
          )}
          <button
            onClick={handleRefresh}
            disabled={refreshing}
            className="btn-secondary text-xs py-2 px-3.5 flex items-center gap-2"
          >
            <span>{refreshing ? '🔄 Updating…' : '🔄 Refresh Data'}</span>
          </button>
        </div>
      </div>

      {/* Mandatory Disclaimer Alert */}
      <div className="p-3.5 mb-6 rounded-xl bg-amber-50/80 dark:bg-amber-950/30 border border-amber-200/80 dark:border-amber-900/50 text-xs text-amber-900 dark:text-amber-300 flex items-start gap-2.5">
        <span className="text-base shrink-0">⚠️</span>
        <p className="leading-relaxed">
          <strong>Mandatory Disclaimer:</strong> Mutual fund investments are subject to market risks; read all scheme-related documents carefully.
          Past performance does not guarantee future returns. Rankings are generated using historical daily NAVs and quantitative consistency metrics for research and educational purposes.
        </p>
      </div>

      {/* Filter Toolbar */}
      <div className="card mb-6 space-y-4">
        {/* Category Selector Tabs */}
        <div>
          <label className="block text-xs font-bold text-slate-500 uppercase tracking-wider mb-2">
            Fund Category
          </label>
          <div className="flex flex-wrap gap-2">
            {CATEGORY_OPTIONS.map((cat) => (
              <button
                key={cat.id}
                onClick={() => setSelectedCategory(cat.id)}
                className={`px-3 py-1.5 rounded-xl text-xs font-medium transition-all ${
                  selectedCategory === cat.id
                    ? 'bg-slate-900 text-white dark:bg-white dark:text-slate-900 shadow-sm font-semibold'
                    : 'bg-slate-100 dark:bg-ink-700 text-slate-600 dark:text-slate-300 hover:bg-slate-200 dark:hover:bg-ink-600'
                }`}
              >
                {cat.label}
              </button>
            ))}
          </div>
        </div>

        {/* Period Selector Tabs */}
        <div className="pt-2 border-t border-slate-100 dark:border-ink-700">
          <label className="block text-xs font-bold text-slate-500 uppercase tracking-wider mb-2">
            Ranking Horizon & Metric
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
      </div>

      {/* Top 5 Mutual Funds Cards Section */}
      <div className="mb-8">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-bold text-slate-900 dark:text-white flex items-center gap-2">
            <span>🏆 Top 5 Mutual Funds</span>
            <span className="text-xs font-normal text-slate-500">
              ({CATEGORY_OPTIONS.find((c) => c.id === selectedCategory)?.label} • {PERIOD_OPTIONS.find((p) => p.id === selectedPeriod)?.label})
            </span>
          </h2>
          <span className="text-xs text-slate-500">
            {compareList.length > 0 ? `${compareList.length}/3 selected to compare` : 'Check boxes to compare funds'}
          </span>
        </div>

        {loading ? (
          <div className="flex justify-center py-20 card">
            <div className="h-8 w-8 animate-spin rounded-full border-4 border-brand-500 border-t-transparent" />
          </div>
        ) : rankings.length === 0 ? (
          <div className="card text-center py-12">
            <p className="text-slate-500">No mutual funds found matching this filter.</p>
          </div>
        ) : (
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
            {rankings.map((fund) => (
              <div
                key={fund.scheme_code}
                className={`card border transition-all flex flex-col justify-between ${
                  compareList.includes(fund.scheme_code)
                    ? 'border-brand-500 ring-2 ring-brand-500/20'
                    : 'border-slate-200/80 dark:border-ink-700 hover:border-brand-400'
                }`}
              >
                <div>
                  {/* Top Bar */}
                  <div className="flex items-start justify-between gap-2 mb-3">
                    <div className="flex items-center gap-2">
                      <span className="flex items-center justify-center h-7 w-7 rounded-lg bg-slate-900 text-white dark:bg-white dark:text-slate-900 font-bold text-xs">
                        #{fund.rank}
                      </span>
                      <div>
                        <h3 className="font-bold text-sm text-slate-900 dark:text-white leading-tight">
                          {fund.scheme_name}
                        </h3>
                        <span className="text-[11px] text-slate-500">
                          {fund.fund_house} • {fund.category}
                        </span>
                      </div>
                    </div>
                    {getRankDeltaBadge(fund.rank_change, fund.rank_delta, fund.streak_days)}
                  </div>

                  {/* NAV & 3Y CAGR Row */}
                  <div className="p-3 rounded-xl bg-slate-50 dark:bg-ink-700/50 mb-3 flex items-center justify-between">
                    <div>
                      <p className="text-[11px] text-slate-500">Current NAV</p>
                      <p className="text-base font-bold text-slate-900 dark:text-white font-mono">
                        {fmtDec(fund.current_nav)}
                      </p>
                    </div>
                    <div className="text-right">
                      <p className="text-[11px] text-slate-500">3-Year CAGR</p>
                      <p className="text-base font-bold font-mono text-emerald-600">
                        +{fund.cagr_3y}%
                      </p>
                    </div>
                  </div>

                  {/* Key Factor Metrics */}
                  <div className="grid grid-cols-3 gap-2 text-center text-xs mb-3">
                    <div className="p-2 rounded-lg bg-slate-100/60 dark:bg-ink-800">
                      <p className="text-[10px] text-slate-400">Consistency</p>
                      <p className="font-bold text-brand-600">{fund.consistency_score}/100</p>
                    </div>
                    <div className="p-2 rounded-lg bg-slate-100/60 dark:bg-ink-800">
                      <p className="text-[10px] text-slate-400">Sharpe</p>
                      <p className="font-bold text-slate-800 dark:text-slate-200">{fund.sharpe_ratio}</p>
                    </div>
                    <div className="p-2 rounded-lg bg-slate-100/60 dark:bg-ink-800">
                      <p className="text-[10px] text-slate-400">Expense</p>
                      <p className="font-semibold text-slate-700 dark:text-slate-300">{fund.expense_ratio}%</p>
                    </div>
                  </div>

                  {/* Why it ranked rationale */}
                  <div className="p-2.5 rounded-lg bg-brand-50/50 dark:bg-brand-950/20 border border-brand-100 dark:border-brand-900/40 text-[11px] text-slate-600 dark:text-slate-300 mb-3">
                    <span className="font-bold text-brand-700 dark:text-brand-400">Why it ranked: </span>
                    {fund.why_ranked}
                  </div>
                </div>

                <div className="flex items-center gap-2 pt-2 border-t border-slate-100 dark:border-ink-700">
                  <button
                    onClick={() => toggleCompare(fund.scheme_code)}
                    className={`flex-1 text-xs py-1.5 rounded-xl font-medium transition ${
                      compareList.includes(fund.scheme_code)
                        ? 'bg-brand-100 text-brand-800 dark:bg-brand-950 dark:text-brand-300 font-bold'
                        : 'bg-slate-100 dark:bg-ink-700 text-slate-600 dark:text-slate-300 hover:bg-slate-200'
                    }`}
                  >
                    {compareList.includes(fund.scheme_code) ? '✓ In Compare' : '+ Compare'}
                  </button>
                  <button
                    onClick={() => openFundModal(fund.scheme_code)}
                    className="btn-secondary text-xs py-1.5 px-3"
                  >
                    Details →
                  </button>
                </div>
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
                  Personalized Mutual Fund Opportunities
                </h2>
                <span className="px-2 py-0.5 rounded text-[11px] font-bold bg-brand-100 text-brand-700 dark:bg-brand-950 dark:text-brand-300">
                  Goal & Risk Matched
                </span>
              </div>
              <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
                Top consistent schemes calibrated for a <strong>{personalizedData.user_profile_context.risk_tolerance}</strong> portfolio
              </p>
            </div>
            <span className="px-3 py-1 rounded-xl text-xs font-bold bg-white dark:bg-ink-700 border border-slate-200 dark:border-ink-600">
              Risk Profile: {personalizedData.user_profile_context.risk_tolerance}
            </span>
          </div>

          <div className="grid md:grid-cols-2 gap-4">
            {personalizedData.suitable_opportunities_for_user.mutual_funds.slice(0, 4).map((item) => (
              <div
                key={item.scheme_code}
                className="p-3.5 rounded-xl bg-white dark:bg-ink-700/70 border border-slate-200/80 dark:border-ink-600 flex flex-col justify-between"
              >
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <div>
                      <h4 className="font-bold text-sm">{item.scheme_name}</h4>
                      <p className="text-xs text-slate-500">{item.category} • Direct Plan</p>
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
                  <span className="text-slate-500">3Y CAGR: <strong>+{item.cagr_3y}%</strong></span>
                  <button onClick={() => openFundModal(item.scheme_code)} className="text-brand-600 font-semibold hover:underline">
                    View Scheme →
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Compare Funds Modal */}
      {showCompareModal && (
        <div className="fixed inset-0 z-50 bg-slate-900/60 backdrop-blur-sm flex items-center justify-center p-4 overflow-y-auto">
          <div className="bg-white dark:bg-ink-800 rounded-2xl max-w-4xl w-full max-h-[90vh] overflow-y-auto shadow-2xl border border-slate-200 dark:border-ink-700 p-6">
            <div className="flex items-center justify-between border-b border-slate-100 dark:border-ink-700 pb-4 mb-4">
              <div>
                <h2 className="text-lg font-bold text-slate-900 dark:text-white">Mutual Fund Comparison</h2>
                <p className="text-xs text-slate-500">Side-by-side risk, CAGR return, and consistency evaluation</p>
              </div>
              <button
                onClick={() => setShowCompareModal(false)}
                className="h-8 w-8 rounded-full bg-slate-100 dark:bg-ink-700 text-slate-500 hover:text-slate-900 flex items-center justify-center font-bold"
              >
                ✕
              </button>
            </div>

            {loadingCompare ? (
              <div className="flex justify-center py-20">
                <div className="h-8 w-8 animate-spin rounded-full border-4 border-brand-500 border-t-transparent" />
              </div>
            ) : comparisonResults.length > 0 ? (
              <div className="overflow-x-auto">
                <table className="w-full text-xs text-left border-collapse">
                  <thead>
                    <tr className="border-b border-slate-200 dark:border-ink-700 bg-slate-50 dark:bg-ink-700">
                      <th className="p-3 font-bold text-slate-600 dark:text-slate-300">Metric</th>
                      {comparisonResults.map((f) => (
                        <th key={f.scheme_code} className="p-3 font-bold text-slate-900 dark:text-white min-w-[200px]">
                          {f.scheme_name}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 dark:divide-ink-700">
                    <tr>
                      <td className="p-3 text-slate-500 font-medium">Category</td>
                      {comparisonResults.map((f) => <td key={f.scheme_code} className="p-3 font-semibold">{f.category}</td>)}
                    </tr>
                    <tr>
                      <td className="p-3 text-slate-500 font-medium">Current NAV</td>
                      {comparisonResults.map((f) => <td key={f.scheme_code} className="p-3 font-mono">{fmtDec(f.current_nav)}</td>)}
                    </tr>
                    <tr>
                      <td className="p-3 text-slate-500 font-medium">Consistency Score</td>
                      {comparisonResults.map((f) => (
                        <td key={f.scheme_code} className="p-3 font-bold text-brand-600">{f.consistency_score}/100</td>
                      ))}
                    </tr>
                    <tr>
                      <td className="p-3 text-slate-500 font-medium">1-Year Return</td>
                      {comparisonResults.map((f) => (
                        <td key={f.scheme_code} className="p-3 font-mono font-bold text-emerald-600">+{f.return_1y}%</td>
                      ))}
                    </tr>
                    <tr>
                      <td className="p-3 text-slate-500 font-medium">3-Year CAGR</td>
                      {comparisonResults.map((f) => (
                        <td key={f.scheme_code} className="p-3 font-mono font-bold text-emerald-600">+{f.cagr_3y}%</td>
                      ))}
                    </tr>
                    <tr>
                      <td className="p-3 text-slate-500 font-medium">5-Year CAGR</td>
                      {comparisonResults.map((f) => (
                        <td key={f.scheme_code} className="p-3 font-mono font-bold text-emerald-600">+{f.cagr_5y}%</td>
                      ))}
                    </tr>
                    <tr>
                      <td className="p-3 text-slate-500 font-medium">Sharpe Ratio</td>
                      {comparisonResults.map((f) => <td key={f.scheme_code} className="p-3 font-semibold">{f.sharpe_ratio}</td>)}
                    </tr>
                    <tr>
                      <td className="p-3 text-slate-500 font-medium">Volatility (Std Dev)</td>
                      {comparisonResults.map((f) => <td key={f.scheme_code} className="p-3">{f.volatility}%</td>)}
                    </tr>
                    <tr>
                      <td className="p-3 text-slate-500 font-medium">Max Drawdown</td>
                      {comparisonResults.map((f) => <td key={f.scheme_code} className="p-3">{f.max_drawdown}%</td>)}
                    </tr>
                    <tr>
                      <td className="p-3 text-slate-500 font-medium">Expense Ratio</td>
                      {comparisonResults.map((f) => <td key={f.scheme_code} className="p-3 font-semibold">{f.expense_ratio}%</td>)}
                    </tr>
                    <tr>
                      <td className="p-3 text-slate-500 font-medium">AUM</td>
                      {comparisonResults.map((f) => <td key={f.scheme_code} className="p-3 font-mono">₹{f.aum_cr.toLocaleString('en-IN')} Cr</td>)}
                    </tr>
                  </tbody>
                </table>
              </div>
            ) : null}
          </div>
        </div>
      )}

      {/* Fund Detail Modal */}
      {selectedScheme && (
        <div className="fixed inset-0 z-50 bg-slate-900/60 backdrop-blur-sm flex items-center justify-center p-4 overflow-y-auto">
          <div className="bg-white dark:bg-ink-800 rounded-2xl max-w-3xl w-full max-h-[90vh] overflow-y-auto shadow-2xl border border-slate-200 dark:border-ink-700 p-6">
            <div className="flex items-start justify-between border-b border-slate-100 dark:border-ink-700 pb-4 mb-4">
              <div>
                <div className="flex items-center gap-2">
                  <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                    {fundDetail?.scheme_name || selectedScheme}
                  </h2>
                  <span className="px-2 py-0.5 rounded text-xs font-bold bg-brand-100 text-brand-700">
                    {fundDetail?.category}
                  </span>
                </div>
                <p className="text-xs text-slate-500 mt-0.5">
                  {fundDetail?.fund_house} • Benchmark: {fundDetail?.benchmark}
                </p>
              </div>
              <button
                onClick={closeFundModal}
                className="h-8 w-8 rounded-full bg-slate-100 dark:bg-ink-700 text-slate-500 hover:text-slate-900 flex items-center justify-center font-bold"
              >
                ✕
              </button>
            </div>

            {loadingModal ? (
              <div className="flex justify-center py-20">
                <div className="h-8 w-8 animate-spin rounded-full border-4 border-brand-500 border-t-transparent" />
              </div>
            ) : fundDetail ? (
              <div className="space-y-6">
                {/* NAV & Multi-Period Returns */}
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                  <div className="p-3 rounded-xl bg-slate-50 dark:bg-ink-700">
                    <p className="text-[11px] text-slate-500">Current NAV</p>
                    <p className="text-base font-bold font-mono">{fmtDec(fundDetail.current_nav)}</p>
                  </div>
                  <div className="p-3 rounded-xl bg-slate-50 dark:bg-ink-700">
                    <p className="text-[11px] text-slate-500">1-Year Return</p>
                    <p className="text-base font-bold font-mono text-emerald-600">
                      +{fundDetail.returns?.return_1y}%
                    </p>
                  </div>
                  <div className="p-3 rounded-xl bg-slate-50 dark:bg-ink-700">
                    <p className="text-[11px] text-slate-500">3-Year CAGR</p>
                    <p className="text-base font-bold font-mono text-emerald-600">
                      +{fundDetail.returns?.cagr_3y}%
                    </p>
                  </div>
                  <div className="p-3 rounded-xl bg-slate-50 dark:bg-ink-700">
                    <p className="text-[11px] text-slate-500">Consistency Score</p>
                    <p className="text-base font-bold font-mono text-brand-600">
                      {fundDetail.scores?.consistency_score}/100
                    </p>
                  </div>
                </div>

                {/* NAV History Chart */}
                {navHistory.length > 0 && (
                  <div>
                    <h3 className="font-bold text-sm mb-2">Historical NAV Trend</h3>
                    <div className="h-56 bg-slate-50 dark:bg-ink-700/30 rounded-xl p-2 border border-slate-100 dark:border-ink-700">
                      <ResponsiveContainer width="100%" height="100%">
                        <AreaChart data={navHistory}>
                          <defs>
                            <linearGradient id="navGrad" x1="0" y1="0" x2="0" y2="1">
                              <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.4} />
                              <stop offset="95%" stopColor="#3b82f6" stopOpacity={0.0} />
                            </linearGradient>
                          </defs>
                          <CartesianGrid strokeDasharray="3 3" opacity={0.3} />
                          <XAxis dataKey="date" tick={{ fontSize: 10 }} />
                          <YAxis domain={['auto', 'auto']} tick={{ fontSize: 10 }} tickFormatter={(v) => `₹${v}`} />
                          <Tooltip formatter={(v: number) => [`₹${v}`, 'NAV']} />
                          <Area type="monotone" dataKey="nav" stroke="#3b82f6" strokeWidth={2} fill="url(#navGrad)" />
                        </AreaChart>
                      </ResponsiveContainer>
                    </div>
                  </div>
                )}

                {/* Fund Metrics & Risk */}
                <div className="grid md:grid-cols-2 gap-4">
                  <div className="p-4 rounded-xl border border-slate-200 dark:border-ink-700">
                    <h3 className="font-bold text-sm mb-3">Scheme Overview</h3>
                    <div className="space-y-2 text-xs">
                      <div className="flex justify-between py-1 border-b border-slate-100 dark:border-ink-700">
                        <span className="text-slate-500">Fund House</span>
                        <span className="font-bold">{fundDetail.fund_house}</span>
                      </div>
                      <div className="flex justify-between py-1 border-b border-slate-100 dark:border-ink-700">
                        <span className="text-slate-500">Expense Ratio</span>
                        <span className="font-bold">{fundDetail.expense_ratio}%</span>
                      </div>
                      <div className="flex justify-between py-1 border-b border-slate-100 dark:border-ink-700">
                        <span className="text-slate-500">AUM</span>
                        <span className="font-bold font-mono">₹{fundDetail.aum_cr?.toLocaleString('en-IN')} Cr</span>
                      </div>
                      <div className="flex justify-between py-1">
                        <span className="text-slate-500">Risk Profile</span>
                        <span className="font-bold text-amber-600">{fundDetail.risk_level}</span>
                      </div>
                    </div>
                  </div>

                  <div className="p-4 rounded-xl border border-slate-200 dark:border-ink-700">
                    <h3 className="font-bold text-sm mb-3">Risk & Return Ratios</h3>
                    <div className="space-y-2 text-xs">
                      <div className="flex justify-between py-1 border-b border-slate-100 dark:border-ink-700">
                        <span className="text-slate-500">Sharpe Ratio</span>
                        <span className="font-bold">{fundDetail.risk_metrics?.sharpe_ratio}</span>
                      </div>
                      <div className="flex justify-between py-1 border-b border-slate-100 dark:border-ink-700">
                        <span className="text-slate-500">Volatility (Std Dev)</span>
                        <span className="font-bold">{fundDetail.risk_metrics?.volatility}%</span>
                      </div>
                      <div className="flex justify-between py-1 border-b border-slate-100 dark:border-ink-700">
                        <span className="text-slate-500">Max Drawdown</span>
                        <span className="font-bold">{fundDetail.risk_metrics?.max_drawdown}%</span>
                      </div>
                      <div className="flex justify-between py-1">
                        <span className="text-slate-500">Alpha over Benchmark</span>
                        <span className="font-bold text-emerald-600">+{fundDetail.risk_metrics?.alpha}%</span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            ) : null}
          </div>
        </div>
      )}
    </AppLayout>
  )
}

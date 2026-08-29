import React, { useEffect, useState } from 'react'
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer, Legend } from 'recharts'
import AppLayout from '../components/AppLayout'
import StatCard from '../components/StatCard'
import ProgressBar from '../components/ProgressBar'
import PriorityBadge from '../components/PriorityBadge'
import EmptyState from '../components/EmptyState'
import { planApi, stocksApi, mutualFundsApi } from '../services/api'
import type { FinancialPlan, StockRankingItem, MutualFundRankingItem } from '../types'

const fmt = (n: number) => `₹${Math.round(n).toLocaleString('en-IN')}`

const ALLOC_COLORS: Record<string, string> = {
  equity: '#20ab6d',
  debt: '#3b82f6',
  gold: '#eab308',
  cash: '#94a3b8',
}

export default function Dashboard() {
  const [plan, setPlan] = useState<FinancialPlan | null>(null)
  const [loading, setLoading] = useState(true)
  const [generating, setGenerating] = useState(false)
  const [error, setError] = useState('')
  const [topStocks, setTopStocks] = useState<StockRankingItem[]>([])
  const [topFunds, setTopFunds] = useState<MutualFundRankingItem[]>([])

  const loadLatest = async () => {
    setLoading(true)
    try {
      const [pData, sData, fData] = await Promise.allSettled([
        planApi.latest(),
        stocksApi.getTop5('overall', undefined, 3),
        mutualFundsApi.getTop5('overall', 'all', 3),
      ])
      if (pData.status === 'fulfilled') setPlan(pData.value)
      if (sData.status === 'fulfilled') setTopStocks(sData.value.rankings || [])
      if (fData.status === 'fulfilled') setTopFunds(fData.value.rankings || [])
      setError('')
    } catch (err: any) {
      if (err?.response?.status === 404) {
        setPlan(null)
      } else if (err?.response?.status === 400) {
        setError('Please complete your financial profile before viewing your dashboard.')
      } else {
        setError('Could not load your financial plan.')
      }
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadLatest()
  }, [])

  const generatePlan = async () => {
    setGenerating(true)
    setError('')
    try {
      const data = await planApi.generate()
      setPlan(data)
    } catch (err: any) {
      setError(err?.response?.data?.detail || 'Could not generate your plan. Please complete your profile first.')
    } finally {
      setGenerating(false)
    }
  }

  if (loading) {
    return (
      <AppLayout>
        <div className="flex justify-center py-24">
          <div className="h-8 w-8 animate-spin rounded-full border-4 border-brand-500 border-t-transparent" />
        </div>
      </AppLayout>
    )
  }

  if (error && !plan) {
    return (
      <AppLayout>
        <EmptyState
          icon="⚠️"
          title="Can't load your dashboard yet"
          description={error}
          actionLabel="Complete Financial Profile"
          actionTo="/profile"
        />
      </AppLayout>
    )
  }

  if (!plan) {
    return (
      <AppLayout>
        <EmptyState
          icon="📊"
          title="No financial plan yet"
          description="Generate your first personalized financial plan based on your profile and goals."
          actionLabel="Complete Financial Profile"
          actionTo="/profile"
        />
      </AppLayout>
    )
  }

  const fs = plan.financial_summary
  const ef = plan.emergency_fund_recommendation
  const rr = plan.retirement_recommendation
  const alloc = plan.investment_allocation
  const health = plan.financial_health_score

  const pieData = Object.entries(alloc.percentages).map(([key, value]) => ({ name: key, value }))

  return (
    <AppLayout>
      <div className="flex items-center justify-between mb-6 flex-wrap gap-3">
        <div>
          <h1 className="text-2xl font-bold">Dashboard</h1>
          <p className="text-slate-500 text-sm">Generated {new Date(plan.created_at).toLocaleString()}</p>
        </div>
        <button onClick={generatePlan} disabled={generating} className="btn-primary">
          {generating ? 'Regenerating…' : 'Regenerate Plan'}
        </button>
      </div>

      {error && (
        <div className="mb-4 rounded-xl bg-red-50 text-red-700 text-sm px-4 py-3 border border-red-200">{error}</div>
      )}

      {/* Market Intelligence Context Banner */}
      <div className="mb-6 rounded-2xl p-4 border border-brand-200/80 dark:border-brand-900/60 bg-gradient-to-r from-brand-50/70 via-white to-brand-50/30 dark:from-brand-950/40 dark:via-ink-800 dark:to-brand-950/20 shadow-sm flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <div className="text-2xl">🌐</div>
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-sm font-bold text-slate-900 dark:text-white">Live Market Intelligence & Macro Regime</h2>
              <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300">
                {plan.market_context?.market_regime || 'Cautiously Bullish'}
              </span>
            </div>
            <p className="text-xs text-slate-600 dark:text-slate-300 mt-0.5">
              Sentiment: <strong>{plan.market_context?.sentiment || 'Cautiously Positive'}</strong> • Risk: <strong>{plan.market_context?.risk_level || 'Medium'}</strong> • Macro context is purely tactical.
            </p>
          </div>
        </div>
        <div className="flex items-center gap-2 shrink-0">
          <a
            href="/market-intelligence"
            className="text-xs font-semibold px-3 py-1.5 rounded-lg bg-brand-600 text-white hover:bg-brand-700 transition shadow-sm"
          >
            Explore Market Intelligence →
          </a>
        </div>
      </div>

      {/* Market Performance Analyzer Highlights */}
      {(topStocks.length > 0 || topFunds.length > 0) && (
        <div className="grid lg:grid-cols-2 gap-4 mb-6">
          {/* Top Stocks Quick Card */}
          <div className="card p-4 flex flex-col justify-between">
            <div>
              <div className="flex items-center justify-between mb-3 border-b border-slate-100 dark:border-ink-700 pb-2">
                <div className="flex items-center gap-2">
                  <span className="text-base">📈</span>
                  <h3 className="font-bold text-sm text-slate-900 dark:text-white">Top Performing Stocks</h3>
                </div>
                <a href="/stock-analyzer" className="text-xs font-semibold text-brand-600 hover:underline">
                  Full Rankings →
                </a>
              </div>
              <div className="space-y-2">
                {topStocks.slice(0, 3).map((s) => (
                  <div
                    key={s.symbol}
                    className="flex items-center justify-between p-2 rounded-lg bg-slate-50 dark:bg-ink-700/50 text-xs"
                  >
                    <div className="flex items-center gap-2">
                      <span className="h-5 w-5 rounded bg-slate-900 text-white dark:bg-white dark:text-slate-900 font-bold text-[10px] flex items-center justify-center">
                        #{s.rank}
                      </span>
                      <div>
                        <span className="font-bold text-slate-900 dark:text-white">{s.symbol}</span>
                        <span className="text-slate-400 text-[10px] ml-1.5">({s.sector})</span>
                      </div>
                    </div>
                    <div className="text-right">
                      <span className="font-bold text-emerald-600 font-mono">
                        +{s.return_1m || s.return_1y || 15.0}%
                      </span>
                      <span className="text-[10px] text-slate-400 ml-1.5 font-mono">{s.overall_performance_score}/100</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Top Mutual Funds Quick Card */}
          <div className="card p-4 flex flex-col justify-between">
            <div>
              <div className="flex items-center justify-between mb-3 border-b border-slate-100 dark:border-ink-700 pb-2">
                <div className="flex items-center gap-2">
                  <span className="text-base">📑</span>
                  <h3 className="font-bold text-sm text-slate-900 dark:text-white">Top Consistent Mutual Funds</h3>
                </div>
                <a href="/mutual-fund-analyzer" className="text-xs font-semibold text-brand-600 hover:underline">
                  Compare & Rank →
                </a>
              </div>
              <div className="space-y-2">
                {topFunds.slice(0, 3).map((f) => (
                  <div
                    key={f.scheme_code}
                    className="flex items-center justify-between p-2 rounded-lg bg-slate-50 dark:bg-ink-700/50 text-xs"
                  >
                    <div className="flex items-center gap-2 min-w-0">
                      <span className="h-5 w-5 rounded bg-slate-900 text-white dark:bg-white dark:text-slate-900 font-bold text-[10px] flex items-center justify-center shrink-0">
                        #{f.rank}
                      </span>
                      <div className="truncate">
                        <span className="font-bold text-slate-900 dark:text-white truncate block">{f.scheme_name}</span>
                        <span className="text-slate-400 text-[10px]">{f.category}</span>
                      </div>
                    </div>
                    <div className="text-right shrink-0 ml-2">
                      <span className="font-bold text-emerald-600 font-mono">+{f.cagr_3y}% 3Y</span>
                      <span className="text-[10px] text-slate-400 ml-1.5 font-mono">Score: {f.consistency_score}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Overview cards */}
      <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        <StatCard label="Monthly Income" value={fmt(fs.total_monthly_income)} />
        <StatCard label="Monthly Expenses" value={fmt(fs.total_monthly_expenses + fs.total_monthly_emi)} subtext="Incl. EMIs" />
        <StatCard
          label="Monthly Surplus"
          value={fmt(fs.monthly_surplus)}
          tone={fs.monthly_surplus >= 0 ? 'positive' : 'negative'}
        />
        <StatCard label="Savings Rate" value={`${fs.savings_rate}%`} tone={fs.savings_rate >= 20 ? 'positive' : 'warning'} />
        <StatCard label="Total Savings & Investments" value={fmt(fs.total_current_investments)} />
        <StatCard label="Debt-to-Income Ratio" value={`${fs.debt_to_income_ratio}%`} subtext={fs.debt_classification}
          tone={fs.debt_classification === 'Dangerous' ? 'negative' : fs.debt_classification === 'High' ? 'warning' : 'positive'} />
        <StatCard label="Financial Health Score" value={`${health.financial_health_score}/100`} subtext={health.financial_health_grade}
          tone={health.financial_health_score >= 75 ? 'positive' : health.financial_health_score >= 40 ? 'warning' : 'negative'} />
        <StatCard label="Retirement Readiness" value={`${rr.retirement_readiness_percentage}%`}
          tone={rr.retirement_readiness_percentage >= 75 ? 'positive' : 'warning'} />
      </div>

      <div className="grid lg:grid-cols-2 gap-6 mb-6">
        {/* Emergency Fund */}
        <div className="card">
          <h2 className="font-semibold mb-4">Emergency Fund</h2>
          <div className="flex justify-between text-sm mb-2">
            <span className="text-slate-500">Current: {fmt(ef.current_emergency_fund)}</span>
            <span className="text-slate-500">Target: {fmt(ef.emergency_fund_target)}</span>
          </div>
          <ProgressBar percentage={(ef.current_emergency_fund / Math.max(1, ef.emergency_fund_target)) * 100}
            colorClass={ef.is_adequate ? 'bg-emerald-500' : 'bg-amber-500'} />
          <p className="text-sm mt-3 text-slate-600 dark:text-slate-300">{ef.recommendation_text}</p>
          {!ef.is_adequate && (
            <p className="text-xs text-slate-500 mt-1">Gap remaining: {fmt(ef.emergency_fund_gap)} ({ef.emergency_months} months of essential expenses recommended)</p>
          )}
        </div>

        {/* Investment Allocation */}
        <div className="card">
          <h2 className="font-semibold mb-2">Investment Allocation</h2>
          <p className="text-xs text-slate-500 mb-2">Monthly investable: {fmt(alloc.monthly_investable_amount)}</p>
          <div className="h-56">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={pieData} dataKey="value" nameKey="name" innerRadius={55} outerRadius={85} paddingAngle={2}>
                  {pieData.map((entry) => (
                    <Cell key={entry.name} fill={ALLOC_COLORS[entry.name] ?? '#cbd5e1'} />
                  ))}
                </Pie>
                <Tooltip formatter={(v: number, n: string) => [`${v}% (${fmt(alloc.monthly_amounts[n as keyof typeof alloc.monthly_amounts])})`, n]} />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Retirement Section */}
      <div className="card mb-6">
        <h2 className="font-semibold mb-4">Retirement Plan</h2>
        <div className="grid sm:grid-cols-3 lg:grid-cols-6 gap-4 text-sm mb-4">
          <div><p className="text-slate-500">Current Age</p><p className="font-semibold">{rr.current_age}</p></div>
          <div><p className="text-slate-500">Retirement Age</p><p className="font-semibold">{rr.retirement_age}</p></div>
          <div><p className="text-slate-500">Years Remaining</p><p className="font-semibold">{rr.years_remaining}</p></div>
          <div><p className="text-slate-500">Corpus Target</p><p className="font-semibold">{fmt(rr.retirement_corpus_target)}</p></div>
          <div><p className="text-slate-500">Projected Corpus</p><p className="font-semibold">{fmt(rr.current_projected_corpus)}</p></div>
          <div><p className="text-slate-500">Gap</p><p className="font-semibold">{fmt(rr.retirement_gap)}</p></div>
        </div>
        <div className="flex justify-between text-sm mb-1.5">
          <span className="text-slate-500">Readiness</span>
          <span className="font-medium">{rr.retirement_readiness_percentage}%</span>
        </div>
        <ProgressBar percentage={rr.retirement_readiness_percentage} />
        <p className="text-sm mt-3 text-slate-600 dark:text-slate-300">{rr.recommendation_text}</p>
      </div>

      {/* Goals */}
      {plan.goal_recommendations.length > 0 && (
        <div className="card mb-6">
          <h2 className="font-semibold mb-4">Financial Goals</h2>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-slate-500 border-b border-slate-200 dark:border-ink-700">
                  <th className="pb-2 pr-4">Goal</th>
                  <th className="pb-2 pr-4">Target</th>
                  <th className="pb-2 pr-4">Target Date</th>
                  <th className="pb-2 pr-4">Monthly SIP</th>
                  <th className="pb-2">Priority</th>
                </tr>
              </thead>
              <tbody>
                {plan.goal_recommendations.map((g) => (
                  <tr key={g.goal_id} className="border-b border-slate-100 dark:border-ink-700 last:border-0">
                    <td className="py-2.5 pr-4 font-medium">{g.name}</td>
                    <td className="py-2.5 pr-4">{fmt(g.inflation_adjusted_target)}</td>
                    <td className="py-2.5 pr-4">{g.years_remaining} yrs</td>
                    <td className="py-2.5 pr-4">{fmt(g.required_monthly_sip)}</td>
                    <td className="py-2.5"><PriorityBadge priority={g.priority.charAt(0).toUpperCase() + g.priority.slice(1)} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Recommendations */}
      <div className="card">
        <h2 className="font-semibold mb-4">Priority Recommendations</h2>
        <div className="space-y-3">
          {plan.priority_actions.map((a) => (
            <div key={a.rank} className="border border-slate-200 dark:border-ink-700 rounded-xl p-4">
              <div className="flex items-center justify-between mb-1.5">
                <p className="font-semibold text-sm">{a.title}</p>
                <PriorityBadge priority={a.priority} />
              </div>
              <p className="text-sm text-slate-600 dark:text-slate-300">{a.explanation}</p>
              <p className="text-sm text-brand-700 dark:text-brand-400 mt-1 font-medium">{a.recommended_action}</p>
            </div>
          ))}
        </div>
      </div>

      <p className="text-xs text-slate-500 mt-6">{plan.disclaimer}</p>
    </AppLayout>
  )
}

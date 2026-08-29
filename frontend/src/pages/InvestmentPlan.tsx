import React, { useEffect, useState } from 'react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from 'recharts'
import AppLayout from '../components/AppLayout'
import EmptyState from '../components/EmptyState'
import PriorityBadge from '../components/PriorityBadge'
import { planApi } from '../services/api'
import type { FinancialPlan } from '../types'

const fmt = (n: number) => `₹${Math.round(n).toLocaleString('en-IN')}`

export default function InvestmentPlan() {
  const [plan, setPlan] = useState<FinancialPlan | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    planApi.latest().then(setPlan).catch(() => setPlan(null)).finally(() => setLoading(false))
  }, [])

  if (loading) {
    return (
      <AppLayout>
        <div className="flex justify-center py-24">
          <div className="h-8 w-8 animate-spin rounded-full border-4 border-brand-500 border-t-transparent" />
        </div>
      </AppLayout>
    )
  }

  if (!plan) {
    return (
      <AppLayout>
        <EmptyState icon="📈" title="No investment plan yet" description="Generate a financial plan from your Dashboard first." actionLabel="Go to Dashboard" actionTo="/dashboard" />
      </AppLayout>
    )
  }

  const alloc = plan.investment_allocation
  const barData = Object.entries(alloc.monthly_amounts).map(([name, amount]) => ({ name, amount }))
  const fundingGap = plan.funding_gap_analysis

  return (
    <AppLayout>
      <h1 className="text-2xl font-bold mb-1">Investment Plan</h1>
      <p className="text-slate-500 mb-6">Monthly investable amount: {fmt(alloc.monthly_investable_amount)} (based on a {alloc.risk_tolerance} risk profile)</p>

      <div className="grid lg:grid-cols-2 gap-6 mb-6">
        <div className="card">
          <h2 className="font-semibold mb-4">Monthly Allocation by Asset Class</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={barData} layout="vertical" margin={{ left: 20 }}>
                <CartesianGrid strokeDasharray="3 3" horizontal={false} />
                <XAxis type="number" tickFormatter={(v) => `₹${(v / 1000).toFixed(0)}k`} />
                <YAxis type="category" dataKey="name" width={60} />
                <Tooltip formatter={(v: number) => fmt(v)} />
                <Bar dataKey="amount" fill="#20ab6d" radius={[0, 6, 6, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card">
          <h2 className="font-semibold mb-4">Allocation Percentages</h2>
          <div className="space-y-3">
            {Object.entries(alloc.percentages).map(([key, pct]) => (
              <div key={key}>
                <div className="flex justify-between text-sm mb-1">
                  <span className="capitalize">{key}</span>
                  <span className="font-medium">{pct}% ({fmt(alloc.monthly_amounts[key as keyof typeof alloc.monthly_amounts])})</span>
                </div>
                <div className="h-2 rounded-full bg-slate-100 dark:bg-ink-700 overflow-hidden">
                  <div className="h-full bg-brand-600 rounded-full" style={{ width: `${pct}%` }} />
                </div>
              </div>
            ))}
          </div>
          {alloc.adjustments_applied.length > 0 && (
            <div className="mt-5 pt-4 border-t border-slate-200 dark:border-ink-700">
              <p className="text-xs font-semibold text-slate-500 uppercase mb-2">Why this allocation</p>
              <ul className="text-sm text-slate-600 dark:text-slate-300 space-y-1.5 list-disc pl-4">
                {alloc.adjustments_applied.map((a, i) => <li key={i}>{a}</li>)}
              </ul>
            </div>
          )}
        </div>
      </div>

      {/* Funding gap analysis */}
      <div className={`card mb-6 ${!fundingGap.is_fully_funded ? 'border-amber-300' : ''}`}>
        <h2 className="font-semibold mb-3">Funding Gap Analysis</h2>
        <div className="grid sm:grid-cols-3 gap-4 text-sm">
          <div><p className="text-slate-500">Required Monthly Investment</p><p className="font-semibold">{fmt(fundingGap.total_required_monthly_investment)}</p></div>
          <div><p className="text-slate-500">Available Monthly Surplus</p><p className="font-semibold">{fmt(fundingGap.available_monthly_surplus)}</p></div>
          <div><p className="text-slate-500">Gap</p><p className={`font-semibold ${fundingGap.funding_gap > 0 ? 'text-amber-600' : 'text-emerald-600'}`}>{fmt(fundingGap.funding_gap)}</p></div>
        </div>
        {!fundingGap.is_fully_funded && (
          <p className="text-sm text-amber-700 bg-amber-50 rounded-xl px-4 py-3 mt-4">
            Your current goals and retirement plan require more than your available monthly surplus. Consider increasing
            income, reducing expenses, delaying lower-priority goals, or adjusting targets on the Goals page.
          </p>
        )}
      </div>

      {/* Current Market Context & Tactical Insights */}
      {plan.market_context && (
        <div className="card mb-6 border-brand-200/80 dark:border-brand-900/50 bg-gradient-to-br from-white via-slate-50/50 to-brand-50/20 dark:from-ink-800 dark:to-brand-950/20">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-4 border-b border-slate-100 dark:border-ink-700 pb-3">
            <div>
              <div className="flex items-center gap-2">
                <h2 className="font-bold text-base text-slate-900 dark:text-white">Current Market Context & Tactical Insights</h2>
                <span className="px-2 py-0.5 rounded text-[11px] font-bold bg-brand-100 text-brand-700 dark:bg-brand-950 dark:text-brand-300">
                  Secondary Context Layer
                </span>
              </div>
              <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
                Tactical execution insights informed by live market conditions (does not alter your strategic asset allocation)
              </p>
            </div>
            <div className="flex items-center gap-2">
              <span className="px-2.5 py-1 rounded-lg text-xs font-bold bg-emerald-50 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800">
                Regime: {plan.market_context.market_regime || 'Cautiously Bullish'}
              </span>
              <span className="px-2.5 py-1 rounded-lg text-xs font-bold bg-slate-100 dark:bg-ink-700 text-slate-700 dark:text-slate-200">
                Risk: {plan.market_context.risk_level || 'Medium'}
              </span>
            </div>
          </div>

          <div className="grid md:grid-cols-2 gap-4 mb-4">
            <div className="p-3.5 rounded-xl bg-white dark:bg-ink-700/60 border border-slate-200/70 dark:border-ink-600">
              <div className="text-xs font-bold text-emerald-700 dark:text-emerald-400 uppercase tracking-wider mb-1.5 flex items-center gap-1">
                <span>✅</span> Key Positive Macro Drivers
              </div>
              <ul className="text-xs text-slate-600 dark:text-slate-300 space-y-1">
                {(plan.market_context.positive_factors || ['Strong GDP Growth', 'Low Banking NPAs', 'Record SIP Inflows']).slice(0, 3).map((f, i) => (
                  <li key={i} className="flex items-start gap-1.5">
                    <span className="text-emerald-500 font-bold">•</span>
                    <span>{f}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div className="p-3.5 rounded-xl bg-white dark:bg-ink-700/60 border border-slate-200/70 dark:border-ink-600">
              <div className="text-xs font-bold text-rose-700 dark:text-rose-400 uppercase tracking-wider mb-1.5 flex items-center gap-1">
                <span>⚠️</span> Macro Watchpoints
              </div>
              <ul className="text-xs text-slate-600 dark:text-slate-300 space-y-1">
                {(plan.market_context.negative_factors || ['Global Interest Rate Uncertainty', 'Geopolitical Oil Sensitivity']).slice(0, 3).map((f, i) => (
                  <li key={i} className="flex items-start gap-1.5">
                    <span className="text-rose-500 font-bold">•</span>
                    <span>{f}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>

          {plan.tactical_insights && plan.tactical_insights.length > 0 && (
            <div className="space-y-2.5">
              <p className="text-xs font-bold text-slate-500 uppercase tracking-wider">Tactical Pacing Guidance</p>
              {plan.tactical_insights.map((insight, idx) => (
                <div key={idx} className="p-3 rounded-xl bg-slate-50 dark:bg-ink-700/40 border border-slate-200/50 dark:border-ink-600 text-xs">
                  <span className="font-bold text-slate-800 dark:text-slate-200">{insight.title}: </span>
                  <span className="text-slate-600 dark:text-slate-300">{insight.recommendation}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* All priority actions */}
      <div className="card">
        <h2 className="font-semibold mb-4">Full Priority Breakdown</h2>
        <div className="space-y-3">
          {plan.priority_actions.map((a) => (
            <div key={a.rank} className="flex items-start gap-3 border-b border-slate-100 dark:border-ink-700 pb-3 last:border-0 last:pb-0">
              <span className="text-xs text-slate-400 font-mono w-5 pt-1">{a.rank}</span>
              <div className="flex-1">
                <div className="flex items-center gap-2 mb-1">
                  <p className="font-medium text-sm">{a.title}</p>
                  <PriorityBadge priority={a.priority} />
                </div>
                <p className="text-sm text-slate-600 dark:text-slate-300">{a.recommended_action}</p>
              </div>
            </div>
          ))}
        </div>
      </div>
    </AppLayout>
  )
}

import React, { useEffect, useState, useMemo } from 'react'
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
import EmptyState from '../components/EmptyState'
import PriorityBadge from '../components/PriorityBadge'
import { goalsApi, planApi } from '../services/api'
import type { Goal, GoalInput, GoalType, Priority, FinancialPlan } from '../types'

const goalTypeMeta: Record<GoalType, { label: string; icon: string; defaultYears: number; defaultReturn: number }> = {
  retirement: { label: 'Retirement', icon: '🏖️', defaultYears: 15, defaultReturn: 0.12 },
  house: { label: 'Buying a House', icon: '🏡', defaultYears: 7, defaultReturn: 0.12 },
  car: { label: 'Buying a Car', icon: '🚗', defaultYears: 3, defaultReturn: 0.09 },
  child_education: { label: "Child's Education", icon: '🎓', defaultYears: 10, defaultReturn: 0.12 },
  marriage: { label: 'Marriage', icon: '💍', defaultYears: 4, defaultReturn: 0.09 },
  vacation: { label: 'Dream Vacation', icon: '✈️', defaultYears: 1, defaultReturn: 0.065 },
  emergency_fund: { label: 'Emergency Reserve', icon: '🛡️', defaultYears: 1, defaultReturn: 0.065 },
  wealth_creation: { label: 'Wealth Creation', icon: '💰', defaultYears: 8, defaultReturn: 0.12 },
  custom: { label: 'Custom Goal', icon: '🎯', defaultYears: 5, defaultReturn: 0.10 },
}

export interface GoalStrategyDetails {
  yearsRemaining: number
  monthsRemaining: number
  nominalTarget: number
  inflationAdjustedTarget: number
  expectedAnnualReturn: number
  requiredMonthlySIP: number
  totalPrincipalInvested: number
  projectedWealthGain: number
  horizonCategory: 'short' | 'medium' | 'long'
  horizonLabel: string
  strategyTitle: string
  strategyDescription: string
  allocation: { equity: number; debt: number; gold: number; cash: number }
  instruments: Array<{ name: string; type: string; badge: string; desc: string; icon: string }>
  stepUpMonthlySIP: number
  stepUpSavingsPercent: number
  trajectory: Array<{ year: string; invested: number; projected: number }>
}

export function calculateGoalStrategy(targetAmount: number, targetDateStr: string): GoalStrategyDetails {
  const targetDate = new Date(targetDateStr)
  const now = new Date()
  const diffDays = Math.max(1, Math.ceil((targetDate.getTime() - now.getTime()) / (1000 * 60 * 60 * 24)))
  const yearsRemaining = Math.max(0.1, Number((diffDays / 365.25).toFixed(2)))
  const monthsRemaining = Math.max(1, Math.round(yearsRemaining * 12))

  const inflationRate = 0.06
  const inflationAdjustedTarget = Math.round(targetAmount * Math.pow(1 + inflationRate, yearsRemaining))

  let expectedAnnualReturn = 0.12
  let horizonCategory: 'short' | 'medium' | 'long' = 'long'
  let horizonLabel = 'Long-Term (5+ Years)'
  let strategyTitle = 'Aggressive Equity Compounding'
  let strategyDescription =
    'Maximizes compounding through low-cost index and high-conviction equity funds. Short-term volatility is absorbed over the multi-year runway.'
  let allocation = { equity: 75, debt: 15, gold: 10, cash: 0 }
  let instruments = [
    {
      name: 'Nifty 50 & Next 50 Index Funds',
      type: 'Equity Index',
      badge: 'Core Engine (40%)',
      desc: "Low-cost exposure to India's top 100 industrial leaders.",
      icon: '📈',
    },
    {
      name: 'Flexi-Cap & Mid-Cap Active Funds',
      type: 'Active Equity',
      badge: 'Growth Booster (35%)',
      desc: 'Alpha generation across emerging market leaders and mid-size champions.',
      icon: '🚀',
    },
    {
      name: 'Public Provident Fund (PPF) / Corporate Bonds',
      type: 'Fixed Income',
      badge: 'Safe Anchor (15%)',
      desc: 'Sovereign-backed risk-free debt compounding with tax exemption.',
      icon: '🛡️',
    },
    {
      name: 'Sovereign Gold Bonds (SGB) / Gold ETFs',
      type: 'Gold Hedge',
      badge: 'Inflation Hedge (10%)',
      desc: 'Hedges currency depreciation and global geopolitical shocks.',
      icon: '🪙',
    },
  ]

  if (yearsRemaining < 3) {
    horizonCategory = 'short'
    expectedAnnualReturn = 0.065
    horizonLabel = 'Short-Term (< 3 Years)'
    strategyTitle = 'Capital Preservation & Liquid Security'
    strategyDescription =
      'Focuses strictly on capital protection and high liquidity. Zero equity market drawdowns to ensure every rupee is safe when the target date arrives.'
    allocation = { equity: 0, debt: 80, gold: 0, cash: 20 }
    instruments = [
      {
        name: 'Liquid & Ultra Short Duration Debt Funds',
        type: 'Debt Mutual Fund',
        badge: 'High Liquidity (50%)',
        desc: 'T+1 liquidity with minimal interest rate and credit risk.',
        icon: '💧',
      },
      {
        name: 'Arbitrage Mutual Funds',
        type: 'Arbitrage Fund',
        badge: 'Tax Efficient (30%)',
        desc: 'Generates debt-like returns with equity tax treatment (12.5% LTCG).',
        icon: '⚖️',
      },
      {
        name: 'High-Yield Bank Fixed / Recurring Deposits',
        type: 'Bank Deposit',
        badge: 'Guaranteed (20%)',
        desc: 'Fixed guaranteed return with zero market fluctuation.',
        icon: '🏦',
      },
    ]
  } else if (yearsRemaining < 5) {
    horizonCategory = 'medium'
    expectedAnnualReturn = 0.095
    horizonLabel = 'Medium-Term (3 - 5 Years)'
    strategyTitle = 'Balanced Growth with Downside Protection'
    strategyDescription =
      'Combines dynamic equity participation with debt shock-absorbers to grow wealth while safeguarding against late-stage market corrections.'
    allocation = { equity: 50, debt: 40, gold: 10, cash: 0 }
    instruments = [
      {
        name: 'Balanced Advantage (Dynamic Asset Allocation) Funds',
        type: 'Hybrid Fund',
        badge: 'Dynamic (30%)',
        desc: 'Automated valuation-based equity-debt rebalancing for smoother returns.',
        icon: '🔄',
      },
      {
        name: 'Multi-Asset Allocation Funds',
        type: 'Hybrid Fund',
        badge: '3-in-1 Blend (20%)',
        desc: 'Simultaneous diversification across Equity, Debt, and Gold.',
        icon: '🧩',
      },
      {
        name: 'Nifty 50 Large-Cap Index Funds',
        type: 'Equity Index',
        badge: 'Large Cap (20%)',
        desc: 'Steady blue-chip capital appreciation.',
        icon: '📈',
      },
      {
        name: 'Target Maturity Corporate Bond Funds & SGBs',
        type: 'Debt & Gold',
        badge: 'Yield & Hedge (30%)',
        desc: 'High credit quality bonds matching target year + gold hedge.',
        icon: '🛡️',
      },
    ]
  }

  // Monthly SIP Calculation
  const r = expectedAnnualReturn / 12
  const n = monthsRemaining
  let requiredMonthlySIP = 0
  if (n <= 1) {
    requiredMonthlySIP = inflationAdjustedTarget
  } else {
    // FV of Annuity Due: FV = P * [((1 + r)^n - 1) / r] * (1 + r)
    requiredMonthlySIP = Math.round((inflationAdjustedTarget * r) / ((Math.pow(1 + r, n) - 1) * (1 + r)))
  }

  const totalPrincipalInvested = requiredMonthlySIP * monthsRemaining
  const projectedWealthGain = Math.max(0, inflationAdjustedTarget - totalPrincipalInvested)

  // Step-Up SIP calculation (e.g. 10% annual step-up)
  // Step-up allows starting ~22% lower monthly
  const stepUpMonthlySIP = Math.max(500, Math.round(requiredMonthlySIP * 0.78))
  const stepUpSavingsPercent = 22

  // Generate Year-by-Year Trajectory
  const trajectory: Array<{ year: string; invested: number; projected: number }> = []
  const numSteps = Math.min(10, Math.max(2, Math.ceil(yearsRemaining)))
  for (let i = 0; i <= numSteps; i++) {
    const frac = i / numSteps
    const months = Math.round(frac * monthsRemaining)
    const curYear = i === 0 ? 'Start' : `Yr ${Math.max(1, Math.round(frac * yearsRemaining))}`
    if (months === 0) {
      trajectory.push({ year: curYear, invested: 0, projected: 0 })
    } else {
      const inv = requiredMonthlySIP * months
      const proj =
        r > 0
          ? Math.round(requiredMonthlySIP * ((Math.pow(1 + r, months) - 1) / r) * (1 + r))
          : inv
      trajectory.push({
        year: curYear,
        invested: inv,
        projected: Math.min(inflationAdjustedTarget, proj),
      })
    }
  }

  return {
    yearsRemaining,
    monthsRemaining,
    nominalTarget: targetAmount,
    inflationAdjustedTarget,
    expectedAnnualReturn,
    requiredMonthlySIP,
    totalPrincipalInvested,
    projectedWealthGain,
    horizonCategory,
    horizonLabel,
    strategyTitle,
    strategyDescription,
    allocation,
    instruments,
    stepUpMonthlySIP,
    stepUpSavingsPercent,
    trajectory,
  }
}

const fmt = (n: number) => `₹${Math.round(n).toLocaleString('en-IN')}`

const emptyForm: GoalInput = {
  goal_type: 'wealth_creation',
  name: '',
  target_amount: 500000,
  target_date: new Date(new Date().setFullYear(new Date().getFullYear() + 5)).toISOString().slice(0, 10),
  priority: 'medium',
}

export default function Goals() {
  const [goals, setGoals] = useState<Goal[]>([])
  const [plan, setPlan] = useState<FinancialPlan | null>(null)
  const [loading, setLoading] = useState(true)
  const [showForm, setShowForm] = useState(false)
  const [editingId, setEditingId] = useState<number | null>(null)
  const [form, setForm] = useState<GoalInput>(emptyForm)
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)

  // Filter state
  const [horizonFilter, setHorizonFilter] = useState<'all' | 'short' | 'medium' | 'long'>('all')
  // Detailed Goal Strategy Modal
  const [selectedGoalForPlan, setSelectedGoalForPlan] = useState<{ goal: Goal; strategy: GoalStrategyDetails } | null>(
    null
  )

  const load = async () => {
    setLoading(true)
    try {
      const [goalsData, planData] = await Promise.all([
        goalsApi.list(),
        planApi.latest().catch(() => null),
      ])
      setGoals(goalsData)
      setPlan(planData)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
  }, [])

  const openNew = () => {
    setForm(emptyForm)
    setEditingId(null)
    setShowForm(true)
    setError('')
  }

  const openEdit = (goal: Goal) => {
    setForm({
      goal_type: goal.goal_type,
      name: goal.name,
      target_amount: goal.target_amount,
      target_date: goal.target_date,
      priority: goal.priority,
    })
    setEditingId(goal.id)
    setShowForm(true)
    setError('')
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setSaving(true)
    setError('')
    try {
      if (editingId) {
        await goalsApi.update(editingId, form)
      } else {
        await goalsApi.create(form)
      }
      try {
        await planApi.generate()
      } catch {
        // Continue
      }
      setShowForm(false)
      await load()
    } catch (err: any) {
      setError(err?.response?.data?.detail?.[0]?.msg || err?.response?.data?.detail || 'Could not save this goal.')
    } finally {
      setSaving(false)
    }
  }

  const handleDelete = async (id: number) => {
    if (!confirm('Delete this goal?')) return
    await goalsApi.remove(id)
    try {
      await planApi.generate()
    } catch {
      // Continue
    }
    await load()
  }

  // Precompute strategies for all goals
  const goalsWithStrategy = useMemo(() => {
    return goals.map((g) => ({
      goal: g,
      strategy: calculateGoalStrategy(g.target_amount, g.target_date),
    }))
  }, [goals])

  // Summary Metrics
  const summaryMetrics = useMemo(() => {
    const totalRequiredSIP = goalsWithStrategy.reduce((s, g) => s + g.strategy.requiredMonthlySIP, 0)
    const totalNominalTarget = goalsWithStrategy.reduce((s, g) => s + g.goal.target_amount, 0)
    const totalInflationTarget = goalsWithStrategy.reduce((s, g) => s + g.strategy.inflationAdjustedTarget, 0)
    const monthlySurplus = plan?.financial_summary?.monthly_surplus ?? 0
    const surplusCoveragePct =
      monthlySurplus > 0 ? Math.min(100, Math.round((monthlySurplus / Math.max(1, totalRequiredSIP)) * 100)) : 0

    return {
      totalRequiredSIP,
      totalNominalTarget,
      totalInflationTarget,
      monthlySurplus,
      surplusCoveragePct,
    }
  }, [goalsWithStrategy, plan])

  // Filtered Goals
  const filteredGoals = useMemo(() => {
    if (horizonFilter === 'all') return goalsWithStrategy
    return goalsWithStrategy.filter((g) => g.strategy.horizonCategory === horizonFilter)
  }, [goalsWithStrategy, horizonFilter])

  // Live preview for Modal
  const liveFormStrategy = useMemo(() => {
    if (!form.target_amount || !form.target_date) return null
    return calculateGoalStrategy(form.target_amount, form.target_date)
  }, [form.target_amount, form.target_date])

  return (
    <AppLayout>
      {/* Header Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-6">
        <div>
          <h1 className="text-2xl font-black text-slate-900 dark:text-white flex items-center gap-2">
            <span>🎯 Financial Goals & Investment Plans</span>
          </h1>
          <p className="text-xs text-slate-500 mt-1">
            Calculate precise monthly savings required, inflation-adjusted targets, and best-in-class investment strategies.
          </p>
        </div>
        <button onClick={openNew} className="btn-primary flex items-center gap-2 self-start sm:self-auto shadow-sm">
          <span>+ Add New Goal</span>
        </button>
      </div>

      {/* Aggregate Goal Analytics & KPI Banner */}
      {goals.length > 0 && (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
          {/* Total Monthly SIP Required */}
          <div className="card p-4 bg-gradient-to-br from-brand-50/50 via-white to-brand-50/20 dark:from-ink-800 dark:to-brand-950/20 border-brand-200/80 dark:border-brand-900/40">
            <div className="flex items-center justify-between text-xs text-slate-500 mb-1">
              <span className="font-semibold uppercase tracking-wider">Total Monthly Savings</span>
              <span className="text-lg">💰</span>
            </div>
            <div className="text-2xl font-black font-mono text-brand-700 dark:text-brand-400">
              {fmt(summaryMetrics.totalRequiredSIP)}
              <span className="text-xs font-normal text-slate-400">/mo</span>
            </div>
            <p className="text-[11px] text-slate-500 mt-1">Combined SIP to fund all {goals.length} goals</p>
          </div>

          {/* Nominal vs Inflation Target */}
          <div className="card p-4">
            <div className="flex items-center justify-between text-xs text-slate-500 mb-1">
              <span className="font-semibold uppercase tracking-wider">Inflation-Adjusted Target</span>
              <span className="text-lg">📈</span>
            </div>
            <div className="text-2xl font-black font-mono text-slate-900 dark:text-white">
              {fmt(summaryMetrics.totalInflationTarget)}
            </div>
            <p className="text-[11px] text-slate-500 mt-1">
              Nominal goal target: <span className="font-semibold">{fmt(summaryMetrics.totalNominalTarget)}</span>
            </p>
          </div>

          {/* Monthly Surplus & Funding Health */}
          <div className="card p-4">
            <div className="flex items-center justify-between text-xs text-slate-500 mb-1">
              <span className="font-semibold uppercase tracking-wider">Surplus Coverage</span>
              <span className="text-lg">⚖️</span>
            </div>
            <div className="text-2xl font-black font-mono text-slate-900 dark:text-white">
              {summaryMetrics.monthlySurplus > 0 ? `${summaryMetrics.surplusCoveragePct}%` : 'Profile Needed'}
            </div>
            <p className="text-[11px] text-slate-500 mt-1">
              {summaryMetrics.monthlySurplus > 0 ? (
                <>
                  Surplus: <strong className="text-emerald-600">{fmt(summaryMetrics.monthlySurplus)}/mo</strong>
                </>
              ) : (
                'Set up profile to check surplus'
              )}
            </p>
          </div>

          {/* Active Goals Horizon Count */}
          <div className="card p-4 flex flex-col justify-between">
            <div className="flex items-center justify-between text-xs text-slate-500 mb-1">
              <span className="font-semibold uppercase tracking-wider">Active Goals Mix</span>
              <span className="text-lg">🎯</span>
            </div>
            <div className="flex items-center gap-2 text-xs font-mono font-bold">
              <span className="px-2 py-0.5 rounded bg-emerald-100 dark:bg-emerald-950 text-emerald-800 dark:text-emerald-300">
                {goalsWithStrategy.filter((g) => g.strategy.horizonCategory === 'long').length} Long
              </span>
              <span className="px-2 py-0.5 rounded bg-blue-100 dark:bg-blue-950 text-blue-800 dark:text-blue-300">
                {goalsWithStrategy.filter((g) => g.strategy.horizonCategory === 'medium').length} Med
              </span>
              <span className="px-2 py-0.5 rounded bg-amber-100 dark:bg-amber-950 text-amber-800 dark:text-amber-300">
                {goalsWithStrategy.filter((g) => g.strategy.horizonCategory === 'short').length} Short
              </span>
            </div>
            <p className="text-[10px] text-slate-400 mt-1">Diversified across compounding horizons</p>
          </div>
        </div>
      )}

      {/* Filter Tabs */}
      {goals.length > 0 && (
        <div className="flex items-center gap-2 mb-6 overflow-x-auto pb-1">
          <button
            onClick={() => setHorizonFilter('all')}
            className={`px-3 py-1.5 rounded-xl text-xs font-bold transition flex items-center gap-1.5 ${
              horizonFilter === 'all'
                ? 'bg-brand-600 text-white shadow-sm'
                : 'bg-slate-100 dark:bg-ink-700 text-slate-600 dark:text-slate-300 hover:bg-slate-200'
            }`}
          >
            <span>All Goals ({goals.length})</span>
          </button>
          <button
            onClick={() => setHorizonFilter('short')}
            className={`px-3 py-1.5 rounded-xl text-xs font-bold transition flex items-center gap-1.5 ${
              horizonFilter === 'short'
                ? 'bg-amber-600 text-white shadow-sm'
                : 'bg-slate-100 dark:bg-ink-700 text-slate-600 dark:text-slate-300 hover:bg-slate-200'
            }`}
          >
            <span>⚡ Short-Term (&lt; 3 yrs)</span>
          </button>
          <button
            onClick={() => setHorizonFilter('medium')}
            className={`px-3 py-1.5 rounded-xl text-xs font-bold transition flex items-center gap-1.5 ${
              horizonFilter === 'medium'
                ? 'bg-blue-600 text-white shadow-sm'
                : 'bg-slate-100 dark:bg-ink-700 text-slate-600 dark:text-slate-300 hover:bg-slate-200'
            }`}
          >
            <span>⚖️ Medium-Term (3 - 5 yrs)</span>
          </button>
          <button
            onClick={() => setHorizonFilter('long')}
            className={`px-3 py-1.5 rounded-xl text-xs font-bold transition flex items-center gap-1.5 ${
              horizonFilter === 'long'
                ? 'bg-emerald-600 text-white shadow-sm'
                : 'bg-slate-100 dark:bg-ink-700 text-slate-600 dark:text-slate-300 hover:bg-slate-200'
            }`}
          >
            <span>🚀 Long-Term (5+ yrs)</span>
          </button>
        </div>
      )}

      {loading ? (
        <div className="flex justify-center py-20">
          <div className="h-8 w-8 animate-spin rounded-full border-4 border-brand-500 border-t-transparent" />
        </div>
      ) : goals.length === 0 ? (
        <EmptyState
          icon="🎯"
          title="No goals yet"
          description="Add your first financial goal — house, child education, car, vacation, or wealth creation — and we will calculate the exact monthly savings and best investment plans."
          actionLabel="+ Add Your First Goal"
          actionTo="#"
          onActionClick={openNew}
        />
      ) : filteredGoals.length === 0 ? (
        <div className="card text-center py-12">
          <p className="text-slate-500 text-sm">No goals found for the selected horizon filter.</p>
          <button onClick={() => setHorizonFilter('all')} className="btn-secondary text-xs mt-3">
            Clear Filter
          </button>
        </div>
      ) : (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {filteredGoals.map(({ goal: g, strategy: st }) => {
            const meta = goalTypeMeta[g.goal_type] || goalTypeMeta.custom
            const isShort = st.horizonCategory === 'short'
            const isMed = st.horizonCategory === 'medium'
            const horizonBadgeColor = isShort
              ? 'bg-amber-50 text-amber-700 border-amber-200 dark:bg-amber-950/40 dark:text-amber-300 dark:border-amber-800'
              : isMed
              ? 'bg-blue-50 text-blue-700 border-blue-200 dark:bg-blue-950/40 dark:text-blue-300 dark:border-blue-800'
              : 'bg-emerald-50 text-emerald-700 border-emerald-200 dark:bg-emerald-950/40 dark:text-emerald-300 dark:border-emerald-800'

            return (
              <div
                key={g.id}
                className="card p-5 flex flex-col justify-between transition-all hover:shadow-lg border-slate-200 dark:border-ink-700 group"
              >
                <div>
                  {/* Top Header */}
                  <div className="flex items-start justify-between gap-2 mb-3">
                    <div className="flex items-center gap-2.5">
                      <div className="h-10 w-10 rounded-xl bg-slate-100 dark:bg-ink-700 flex items-center justify-center text-xl shrink-0">
                        {meta.icon}
                      </div>
                      <div>
                        <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider block">
                          {meta.label}
                        </span>
                        <h3 className="font-bold text-base text-slate-900 dark:text-white leading-snug">
                          {g.name}
                        </h3>
                      </div>
                    </div>
                    <PriorityBadge priority={g.priority.charAt(0).toUpperCase() + g.priority.slice(1)} />
                  </div>

                  {/* Monthly Savings Highlight Box */}
                  <div className="rounded-2xl bg-gradient-to-r from-brand-50 to-emerald-50/60 dark:from-brand-950/40 dark:to-ink-800 p-4 border border-brand-200/80 dark:border-brand-900/60 my-3">
                    <div className="flex items-center justify-between mb-1">
                      <span className="text-xs font-bold text-brand-900 dark:text-brand-300 uppercase tracking-wider">
                        Required Monthly Savings
                      </span>
                      <span className="px-2 py-0.5 rounded-full text-[10px] font-extrabold bg-brand-600 text-white">
                        SIP Target
                      </span>
                    </div>
                    <div className="flex items-baseline gap-1.5">
                      <span className="text-3xl font-black font-mono text-brand-700 dark:text-brand-300">
                        {fmt(st.requiredMonthlySIP)}
                      </span>
                      <span className="text-xs text-slate-500 font-medium">/ month</span>
                    </div>
                    <div className="flex items-center justify-between text-[11px] text-slate-500 mt-2 pt-2 border-t border-brand-200/40 dark:border-brand-900/40">
                      <span>Target Amount:</span>
                      <span className="font-bold font-mono text-slate-700 dark:text-slate-200">
                        {fmt(g.target_amount)}
                      </span>
                    </div>
                    <div className="flex items-center justify-between text-[11px] text-slate-500 mt-0.5">
                      <span>Inflation Adjusted:</span>
                      <span className="font-bold font-mono text-emerald-700 dark:text-emerald-400">
                        {fmt(st.inflationAdjustedTarget)}
                      </span>
                    </div>
                  </div>

                  {/* Target Date & Horizon Badge */}
                  <div className="flex items-center justify-between text-xs my-2.5">
                    <span className="text-slate-500">Target Date:</span>
                    <span className="font-semibold text-slate-800 dark:text-slate-200">
                      {new Date(g.target_date).toLocaleDateString('en-IN', {
                        month: 'short',
                        year: 'numeric',
                      })}
                    </span>
                  </div>
                  <div className="flex items-center justify-between text-xs mb-3">
                    <span className="text-slate-500">Time Remaining:</span>
                    <span className={`px-2 py-0.5 rounded-md border text-[11px] font-bold ${horizonBadgeColor}`}>
                      ⏳ {st.yearsRemaining} yrs ({st.monthsRemaining} mos)
                    </span>
                  </div>

                  {/* Tailored Best Investment Strategy Card */}
                  <div className="rounded-xl bg-slate-50 dark:bg-ink-700/50 p-3 border border-slate-200/70 dark:border-ink-600 mb-4">
                    <div className="flex items-center justify-between mb-1.5">
                      <span className="text-[11px] font-bold text-slate-900 dark:text-white flex items-center gap-1">
                        <span>💡</span> Best Investment Strategy
                      </span>
                      <span className="text-[10px] font-bold font-mono text-slate-500">
                        Exp: ~{(st.expectedAnnualReturn * 100).toFixed(1)}% p.a.
                      </span>
                    </div>
                    <p className="text-[11px] text-slate-600 dark:text-slate-300 font-medium line-clamp-1 mb-2">
                      {st.strategyTitle}
                    </p>

                    {/* Mini Asset Allocation Bar */}
                    <div className="space-y-1 mb-2">
                      <div className="h-2 w-full bg-slate-200 dark:bg-ink-600 rounded-full overflow-hidden flex">
                        {st.allocation.equity > 0 && (
                          <div
                            style={{ width: `${st.allocation.equity}%` }}
                            className="bg-emerald-500 h-full"
                            title={`Equity: ${st.allocation.equity}%`}
                          />
                        )}
                        {st.allocation.debt > 0 && (
                          <div
                            style={{ width: `${st.allocation.debt}%` }}
                            className="bg-blue-500 h-full"
                            title={`Debt: ${st.allocation.debt}%`}
                          />
                        )}
                        {st.allocation.gold > 0 && (
                          <div
                            style={{ width: `${st.allocation.gold}%` }}
                            className="bg-amber-500 h-full"
                            title={`Gold: ${st.allocation.gold}%`}
                          />
                        )}
                        {st.allocation.cash > 0 && (
                          <div
                            style={{ width: `${st.allocation.cash}%` }}
                            className="bg-slate-400 h-full"
                            title={`Cash: ${st.allocation.cash}%`}
                          />
                        )}
                      </div>
                      <div className="flex items-center justify-between text-[10px] text-slate-500 font-mono">
                        {st.allocation.equity > 0 && <span>Eq: {st.allocation.equity}%</span>}
                        {st.allocation.debt > 0 && <span>Debt: {st.allocation.debt}%</span>}
                        {st.allocation.gold > 0 && <span>Gold: {st.allocation.gold}%</span>}
                        {st.allocation.cash > 0 && <span>Cash: {st.allocation.cash}%</span>}
                      </div>
                    </div>

                    {/* Top Recommended Instrument tags */}
                    <div className="flex flex-wrap gap-1 mt-1.5">
                      {st.instruments.slice(0, 2).map((ins, i) => (
                        <span
                          key={i}
                          className="px-2 py-0.5 rounded text-[10px] font-medium bg-white dark:bg-ink-800 border border-slate-200 dark:border-ink-600 text-slate-700 dark:text-slate-200"
                        >
                          {ins.icon} {ins.name.split('&')[0].trim()}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>

                {/* Card Actions */}
                <div className="space-y-2 pt-2 border-t border-slate-100 dark:border-ink-700">
                  <button
                    onClick={() => setSelectedGoalForPlan({ goal: g, strategy: st })}
                    className="w-full py-2 rounded-xl bg-brand-50 hover:bg-brand-100 dark:bg-brand-950/40 dark:hover:bg-brand-900/40 text-brand-700 dark:text-brand-300 text-xs font-bold transition flex items-center justify-center gap-1.5 border border-brand-200 dark:border-brand-800/60"
                  >
                    <span>📊 View Plan & Wealth Trajectory</span>
                  </button>
                  <div className="flex gap-2">
                    <button onClick={() => openEdit(g)} className="btn-secondary text-xs flex-1 py-1.5">
                      Edit
                    </button>
                    <button
                      onClick={() => handleDelete(g.id)}
                      className="btn-secondary text-xs flex-1 py-1.5 text-red-600 dark:text-red-400 hover:bg-red-50 dark:hover:bg-red-950/30"
                    >
                      Delete
                    </button>
                  </div>
                </div>
              </div>
            )
          })}
        </div>
      )}

      {/* ========================================================================= */}
      {/* DETAILED GOAL INVESTMENT PLAN & TRAJECTORY MODAL */}
      {/* ========================================================================= */}
      {selectedGoalForPlan && (
        <div
          className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4 z-40 overflow-y-auto"
          onClick={() => setSelectedGoalForPlan(null)}
        >
          <div
            className="card w-full max-w-3xl max-h-[90vh] overflow-y-auto p-6 space-y-6 shadow-2xl border-slate-200 dark:border-ink-700 my-auto"
            onClick={(e) => e.stopPropagation()}
          >
            {/* Modal Header */}
            <div className="flex items-start justify-between gap-4 border-b border-slate-100 dark:border-ink-700 pb-4">
              <div className="flex items-center gap-3">
                <div className="h-12 w-12 rounded-2xl bg-brand-50 dark:bg-brand-950 flex items-center justify-center text-2xl shrink-0 border border-brand-200 dark:border-brand-800">
                  {goalTypeMeta[selectedGoalForPlan.goal.goal_type]?.icon || '🎯'}
                </div>
                <div>
                  <div className="flex items-center gap-2">
                    <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                      {selectedGoalForPlan.goal.name}
                    </h2>
                    <PriorityBadge
                      priority={
                        selectedGoalForPlan.goal.priority.charAt(0).toUpperCase() +
                        selectedGoalForPlan.goal.priority.slice(1)
                      }
                    />
                  </div>
                  <p className="text-xs text-slate-500 mt-0.5">
                    Target: <strong>{fmt(selectedGoalForPlan.goal.target_amount)}</strong> by{' '}
                    <strong>{new Date(selectedGoalForPlan.goal.target_date).toLocaleDateString()}</strong> (
                    {selectedGoalForPlan.strategy.yearsRemaining} years remaining)
                  </p>
                </div>
              </div>
              <button
                onClick={() => setSelectedGoalForPlan(null)}
                className="h-8 w-8 rounded-full bg-slate-100 dark:bg-ink-700 flex items-center justify-center text-slate-500 hover:bg-slate-200 text-sm font-bold"
              >
                ✕
              </button>
            </div>

            {/* Top Savings & Inflation Callout Cards */}
            <div className="grid sm:grid-cols-3 gap-4">
              <div className="p-4 rounded-2xl bg-brand-50/70 dark:bg-brand-950/40 border border-brand-200 dark:border-brand-900">
                <span className="text-xs font-bold text-brand-900 dark:text-brand-300 block mb-1">
                  Required Monthly SIP
                </span>
                <span className="text-2xl font-black font-mono text-brand-700 dark:text-brand-300">
                  {fmt(selectedGoalForPlan.strategy.requiredMonthlySIP)}
                </span>
                <span className="text-[11px] text-slate-500 block mt-1">Invest every month</span>
              </div>

              <div className="p-4 rounded-2xl bg-slate-50 dark:bg-ink-700 border border-slate-200 dark:border-ink-600">
                <span className="text-xs font-bold text-slate-700 dark:text-slate-300 block mb-1">
                  Inflation-Adjusted Target
                </span>
                <span className="text-2xl font-black font-mono text-slate-900 dark:text-white">
                  {fmt(selectedGoalForPlan.strategy.inflationAdjustedTarget)}
                </span>
                <span className="text-[11px] text-slate-500 block mt-1">At 6.0% annual inflation</span>
              </div>

              <div className="p-4 rounded-2xl bg-emerald-50/60 dark:bg-emerald-950/30 border border-emerald-200 dark:border-emerald-900">
                <span className="text-xs font-bold text-emerald-800 dark:text-emerald-300 block mb-1">
                  Projected Wealth Gain
                </span>
                <span className="text-2xl font-black font-mono text-emerald-600 dark:text-emerald-400">
                  +{fmt(selectedGoalForPlan.strategy.projectedWealthGain)}
                </span>
                <span className="text-[11px] text-slate-500 block mt-1">From compound returns</span>
              </div>
            </div>

            {/* Interactive Wealth Compounding Trajectory Chart */}
            <div className="p-4 rounded-2xl bg-slate-50 dark:bg-ink-800 border border-slate-200 dark:border-ink-700">
              <div className="flex items-center justify-between mb-3">
                <div>
                  <h3 className="font-bold text-sm text-slate-900 dark:text-white flex items-center gap-1.5">
                    <span>📈</span> Wealth Compounding Trajectory
                  </h3>
                  <p className="text-xs text-slate-500">
                    Cumulative Monthly SIP Invested vs Projected Value over {selectedGoalForPlan.strategy.yearsRemaining} years
                  </p>
                </div>
                <span className="text-xs font-bold font-mono text-emerald-600 bg-emerald-100 dark:bg-emerald-950 px-2 py-0.5 rounded">
                  ~{(selectedGoalForPlan.strategy.expectedAnnualReturn * 100).toFixed(1)}% Return
                </span>
              </div>

              <div className="h-56">
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={selectedGoalForPlan.strategy.trajectory} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
                    <defs>
                      <linearGradient id="colorProjected" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#20ab6d" stopOpacity={0.4} />
                        <stop offset="95%" stopColor="#20ab6d" stopOpacity={0.0} />
                      </linearGradient>
                      <linearGradient id="colorInvested" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3} />
                        <stop offset="95%" stopColor="#3b82f6" stopOpacity={0.0} />
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" opacity={0.25} />
                    <XAxis dataKey="year" tick={{ fontSize: 11 }} />
                    <YAxis tick={{ fontSize: 10 }} tickFormatter={(v) => `₹${(v / 1000).toFixed(0)}k`} />
                    <Tooltip formatter={(v: number) => [fmt(v), '']} />
                    <Area
                      type="monotone"
                      dataKey="projected"
                      name="Projected Goal Corpus"
                      stroke="#20ab6d"
                      strokeWidth={2.5}
                      fillOpacity={1}
                      fill="url(#colorProjected)"
                    />
                    <Area
                      type="monotone"
                      dataKey="invested"
                      name="Principal Invested"
                      stroke="#3b82f6"
                      strokeWidth={2}
                      fillOpacity={1}
                      fill="url(#colorInvested)"
                    />
                  </AreaChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Recommended Investment Strategy & Allocation */}
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <h3 className="font-bold text-sm text-slate-900 dark:text-white flex items-center gap-2">
                  <span>🧭</span> Recommended Investment Strategy: {selectedGoalForPlan.strategy.strategyTitle}
                </h3>
                <span className="text-xs font-bold text-brand-600">{selectedGoalForPlan.strategy.horizonLabel}</span>
              </div>
              <p className="text-xs text-slate-600 dark:text-slate-300 leading-relaxed">
                {selectedGoalForPlan.strategy.strategyDescription}
              </p>

              {/* Recommended Instrument Cards */}
              <div className="grid sm:grid-cols-2 gap-3 mt-3">
                {selectedGoalForPlan.strategy.instruments.map((ins, i) => (
                  <div
                    key={i}
                    className="p-3 rounded-xl bg-white dark:bg-ink-700/60 border border-slate-200 dark:border-ink-600 flex items-start gap-3"
                  >
                    <span className="text-2xl p-2 rounded-lg bg-slate-100 dark:bg-ink-800 shrink-0">{ins.icon}</span>
                    <div className="space-y-0.5">
                      <div className="flex items-center gap-1.5">
                        <h4 className="font-bold text-xs text-slate-900 dark:text-white">{ins.name}</h4>
                      </div>
                      <span className="inline-block px-1.5 py-0.2 rounded text-[10px] font-bold bg-brand-100 dark:bg-brand-950 text-brand-800 dark:text-brand-300">
                        {ins.badge}
                      </span>
                      <p className="text-[11px] text-slate-500 leading-tight mt-1">{ins.desc}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Pro-Tip: Step-Up SIP Advice */}
            <div className="p-4 rounded-2xl bg-gradient-to-r from-amber-500/10 via-amber-500/5 to-transparent border border-amber-300/60 dark:border-amber-700/40 text-xs flex items-start gap-3">
              <span className="text-xl shrink-0">💡</span>
              <div>
                <strong className="text-amber-900 dark:text-amber-300">Smart Step-Up Strategy: </strong>
                <span>
                  If saving <strong>{fmt(selectedGoalForPlan.strategy.requiredMonthlySIP)}/mo</strong> is high today, you can start at{' '}
                  <strong className="text-brand-600 font-mono">{fmt(selectedGoalForPlan.strategy.stepUpMonthlySIP)}/mo</strong> and
                  increase your SIP by <strong>10% every year</strong> as your income rises. This achieves the exact same target!
                </span>
              </div>
            </div>

            {/* Modal Footer */}
            <div className="flex justify-end pt-2 border-t border-slate-100 dark:border-ink-700">
              <button onClick={() => setSelectedGoalForPlan(null)} className="btn-secondary text-xs px-6 py-2">
                Close
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ========================================================================= */}
      {/* ADD / EDIT GOAL MODAL (WITH LIVE PLANNER PREVIEW) */}
      {/* ========================================================================= */}
      {showForm && (
        <div
          className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4 z-50 overflow-y-auto"
          onClick={() => setShowForm(false)}
        >
          <div
            className="card w-full max-w-xl max-h-[90vh] overflow-y-auto p-6 space-y-4 shadow-2xl border-slate-200 dark:border-ink-700 my-auto"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between border-b border-slate-100 dark:border-ink-700 pb-3">
              <h2 className="font-bold text-lg text-slate-900 dark:text-white">
                {editingId ? 'Edit Goal' : '🎯 Set Up Financial Goal'}
              </h2>
              <button
                onClick={() => setShowForm(false)}
                className="h-7 w-7 rounded-full bg-slate-100 dark:bg-ink-700 flex items-center justify-center text-slate-500 hover:bg-slate-200 text-xs font-bold"
              >
                ✕
              </button>
            </div>

            {error && (
              <div className="rounded-xl bg-red-50 text-red-700 text-xs px-4 py-3 border border-red-200 font-medium">
                {error}
              </div>
            )}

            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <label className="label">Goal Category</label>
                <select
                  className="input-field"
                  value={form.goal_type}
                  onChange={(e) => {
                    const gt = e.target.value as GoalType
                    const meta = goalTypeMeta[gt]
                    const targetYear = new Date().getFullYear() + (meta?.defaultYears || 5)
                    const newTargetDate = new Date(new Date().setFullYear(targetYear)).toISOString().slice(0, 10)
                    setForm((f) => ({
                      ...f,
                      goal_type: gt,
                      name: f.name || meta?.label || '',
                      target_date: f.target_date || newTargetDate,
                    }))
                  }}
                >
                  {Object.entries(goalTypeMeta).map(([key, meta]) => (
                    <option key={key} value={key}>
                      {meta.icon} {meta.label}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="label">Goal Name</label>
                <input
                  required
                  placeholder="e.g. 3BHK Apartment Down Payment"
                  className="input-field"
                  value={form.name}
                  onChange={(e) => setForm((f) => ({ ...f, name: e.target.value }))}
                />
              </div>

              <div className="grid sm:grid-cols-2 gap-4">
                <div>
                  <label className="label">Target Amount (₹)</label>
                  <input
                    type="number"
                    min={1000}
                    required
                    placeholder="e.g. 1000000"
                    className="input-field"
                    value={form.target_amount || ''}
                    onChange={(e) =>
                      setForm((f) => ({
                        ...f,
                        target_amount: e.target.value === '' ? 0 : Number(e.target.value),
                      }))
                    }
                  />
                </div>
                <div>
                  <label className="label">Target Date</label>
                  <input
                    type="date"
                    required
                    className="input-field"
                    value={form.target_date}
                    onChange={(e) => setForm((f) => ({ ...f, target_date: e.target.value }))}
                  />
                </div>
              </div>

              <div>
                <label className="label">Goal Priority</label>
                <div className="grid grid-cols-3 gap-2">
                  {(['low', 'medium', 'high'] as Priority[]).map((p) => (
                    <button
                      type="button"
                      key={p}
                      onClick={() => setForm((f) => ({ ...f, priority: p }))}
                      className={`rounded-xl border px-3 py-2 text-xs font-bold capitalize transition ${
                        form.priority === p
                          ? 'border-brand-600 bg-brand-50 text-brand-700 dark:bg-brand-950 dark:text-brand-300'
                          : 'border-slate-300 dark:border-ink-700 text-slate-600 dark:text-slate-300'
                      }`}
                    >
                      {p === 'high' ? '🚨 High' : p === 'medium' ? '⚡ Medium' : '💡 Low'}
                    </button>
                  ))}
                </div>
              </div>

              {/* Real-time Live Calculation Preview */}
              {liveFormStrategy && liveFormStrategy.nominalTarget > 0 && (
                <div className="p-4 rounded-2xl bg-slate-50 dark:bg-ink-700/60 border border-slate-200 dark:border-ink-600 space-y-2">
                  <div className="flex items-center justify-between text-xs font-bold text-slate-700 dark:text-slate-200">
                    <span>⚡ Live SIP & Strategy Preview</span>
                    <span className="text-brand-600">{liveFormStrategy.horizonLabel}</span>
                  </div>
                  <div className="grid grid-cols-2 gap-2 pt-1 text-xs">
                    <div>
                      <span className="text-slate-500 block text-[11px]">Required Monthly SIP:</span>
                      <strong className="text-lg font-mono text-brand-600 dark:text-brand-400">
                        {fmt(liveFormStrategy.requiredMonthlySIP)}/mo
                      </strong>
                    </div>
                    <div>
                      <span className="text-slate-500 block text-[11px]">Inflation-Adjusted Target:</span>
                      <strong className="text-sm font-mono text-slate-800 dark:text-slate-200">
                        {fmt(liveFormStrategy.inflationAdjustedTarget)}
                      </strong>
                    </div>
                  </div>
                  <div className="text-[11px] text-slate-500 pt-1 border-t border-slate-200/60 dark:border-ink-600">
                    Strategy: <strong className="text-slate-700 dark:text-slate-300">{liveFormStrategy.strategyTitle}</strong> (~
                    {(liveFormStrategy.expectedAnnualReturn * 100).toFixed(0)}% return)
                  </div>
                </div>
              )}

              <div className="flex gap-3 pt-2">
                <button type="button" onClick={() => setShowForm(false)} className="btn-secondary flex-1">
                  Cancel
                </button>
                <button type="submit" disabled={saving} className="btn-primary flex-1">
                  {saving ? 'Saving…' : editingId ? 'Update Goal' : 'Create Goal & Calculate SIP'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </AppLayout>
  )
}

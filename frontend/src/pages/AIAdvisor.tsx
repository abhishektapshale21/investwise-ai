import React, { useEffect, useState, useMemo } from 'react'
import {
  PieChart,
  Pie,
  Cell,
  ResponsiveContainer,
  Tooltip,
  Legend,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  AreaChart,
  Area,
} from 'recharts'
import AppLayout from '../components/AppLayout'
import EmptyState from '../components/EmptyState'
import { aiApi, planApi, modelMetricsApi } from '../services/api'
import type { FinancialPlan } from '../types'

const ALLOC_COLORS: Record<string, string> = {
  Equity: '#20ab6d',
  Debt: '#3b82f6',
  Gold: '#eab308',
  Cash: '#94a3b8',
}

const fmt = (n: number) => `₹${Math.round(n).toLocaleString('en-IN')}`

export default function AIAdvisor() {
  const [plan, setPlan] = useState<FinancialPlan | null>(null)
  const [explanation, setExplanation] = useState<string>('')
  const [source, setSource] = useState<string>('')
  const [loadingPlan, setLoadingPlan] = useState(true)
  const [loadingExplanation, setLoadingExplanation] = useState(false)
  const [error, setError] = useState('')
  const [activeTab, setActiveTab] = useState<'journey' | 'allocation' | 'health' | 'cashflow' | 'actions' | 'full_text'>('journey')
  const [feedbackRating, setFeedbackRating] = useState(5)
  const [feedbackSubmitted, setFeedbackSubmitted] = useState(false)
  const [selectedAssetDetail, setSelectedAssetDetail] = useState<string>('Equity')
  const [completedActions, setCompletedActions] = useState<Record<number, boolean>>({})
  const [whatIfExtraSIP, setWhatIfExtraSIP] = useState<number>(5000)

  useEffect(() => {
    planApi
      .latest()
      .then((p) => {
        setPlan(p)
        if (p?.plan_id) {
          fetchExplanation(p.plan_id)
        }
      })
      .catch(() => setPlan(null))
      .finally(() => setLoadingPlan(false))
  }, [])

  const fetchExplanation = async (planId?: number) => {
    setLoadingExplanation(true)
    setError('')
    try {
      const data = await aiApi.explainPlan(planId)
      setExplanation(data.explanation)
      setSource(data.source)
    } catch (err: any) {
      setError(err?.response?.data?.detail || 'Could not generate an explanation right now.')
    } finally {
      setLoadingExplanation(false)
    }
  }

  const handleFeedback = async (rating: number) => {
    setFeedbackRating(rating)
    try {
      await modelMetricsApi.submitFeedback({
        feedback_type: 'ai_explanation',
        rating,
        is_helpful: rating >= 4,
        comment: 'Rated from AI Advisor pictorial page.',
        target_id: plan?.plan_id ? `plan_${plan.plan_id}` : undefined,
      })
      setFeedbackSubmitted(true)
      setTimeout(() => setFeedbackSubmitted(false), 3000)
    } catch (e) {
      console.error(e)
    }
  }

  const toggleActionDone = (index: number) => {
    setCompletedActions((prev) => ({ ...prev, [index]: !prev[index] }))
  }

  // Trajectory Simulation Data
  const trajectoryData = useMemo(() => {
    if (!plan) return []
    const curAge = plan.retirement_recommendation?.current_age || 30
    const retAge = plan.retirement_recommendation?.retirement_age || 60
    const years = Math.max(1, retAge - curAge)
    const monthlySIP = Math.max(0, plan.financial_summary?.monthly_surplus || 10000)
    const annualReturn = plan.retirement_recommendation?.expected_annual_return || 0.12
    const monthlyRate = annualReturn / 12

    const points = []
    const stepYears = Math.max(1, Math.floor(years / 6))

    for (let yr = 0; yr <= years; yr += stepYears) {
      const age = curAge + yr
      const months = yr * 12
      const invested = monthlySIP * months
      let projected = invested
      if (months > 0 && monthlyRate > 0) {
        projected = Math.round(monthlySIP * ((Math.pow(1 + monthlyRate, months) - 1) / monthlyRate) * (1 + monthlyRate))
      }
      points.push({
        age: `Age ${age}`,
        yearLabel: yr === 0 ? 'Now' : `+${yr} yrs`,
        invested,
        projected,
        targetCorpus: plan.retirement_recommendation?.retirement_corpus_target || 0,
      })
    }

    // Ensure final retirement age point exists
    if (points[points.length - 1]?.age !== `Age ${retAge}`) {
      const months = years * 12
      const invested = monthlySIP * months
      const projected = Math.round(
        monthlySIP * ((Math.pow(1 + monthlyRate, months) - 1) / monthlyRate) * (1 + monthlyRate)
      )
      points.push({
        age: `Age ${retAge}`,
        yearLabel: `Retirement`,
        invested,
        projected,
        targetCorpus: plan.retirement_recommendation?.retirement_corpus_target || 0,
      })
    }

    return points
  }, [plan])

  // What-If Extra Wealth Calculation
  const extraWealthResult = useMemo(() => {
    if (!plan) return 0
    const curAge = plan.retirement_recommendation?.current_age || 30
    const retAge = plan.retirement_recommendation?.retirement_age || 60
    const years = Math.max(1, retAge - curAge)
    const months = years * 12
    const annualReturn = plan.retirement_recommendation?.expected_annual_return || 0.12
    const monthlyRate = annualReturn / 12
    if (months > 0 && monthlyRate > 0) {
      return Math.round(whatIfExtraSIP * ((Math.pow(1 + monthlyRate, months) - 1) / monthlyRate) * (1 + monthlyRate))
    }
    return whatIfExtraSIP * months
  }, [plan, whatIfExtraSIP])

  if (loadingPlan) {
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
        <EmptyState
          icon="🤖"
          title="No plan to explain yet"
          description="Generate a financial plan on your Dashboard, then come back here for an AI-powered visual walkthrough."
          actionLabel="Go to Dashboard"
          actionTo="/dashboard"
        />
      </AppLayout>
    )
  }

  const fs = plan.financial_summary
  const hs = plan.financial_health_score
  const ef = plan.emergency_fund_recommendation
  const rr = plan.retirement_recommendation
  const alloc = plan.investment_allocation || plan.strategic_allocation || {}
  const pct = alloc.percentages || { equity: 60, debt: 30, gold: 5, cash: 5 }
  const actions = plan.priority_actions || []
  const mc: any = plan.market_context || {}

  // Allocation data for donut chart
  const allocData = [
    { name: 'Equity', value: pct.equity || 0, icon: '📈', desc: 'Long-term wealth compounding' },
    { name: 'Debt', value: pct.debt || 0, icon: '🛡️', desc: 'Stability and regular income' },
    { name: 'Gold', value: pct.gold || 0, icon: '🪙', desc: 'Inflation & currency hedge' },
    { name: 'Cash', value: pct.cash || 0, icon: '💵', desc: 'Liquidity & emergencies' },
  ].filter((d) => d.value > 0)

  // Cash flow visual breakdown
  const cashflowData = [
    { name: 'Total Income', amount: fs.total_monthly_income, fill: '#20ab6d' },
    { name: 'Living Expenses', amount: fs.total_monthly_expenses, fill: '#f59e0b' },
    { name: 'Debt EMIs', amount: fs.total_monthly_emi, fill: '#ef4444' },
    { name: 'Investable Surplus', amount: Math.max(0, fs.monthly_surplus), fill: '#3b82f6' },
  ]

  // Instrument blueprint details per asset class
  const assetBlueprintDetails: Record<
    string,
    { title: string; share: number; targetAmount: number; instruments: Array<{ name: string; tag: string; desc: string; icon: string }> }
  > = {
    Equity: {
      title: 'Equity Engine (Growth & Wealth Creation)',
      share: pct.equity || 60,
      targetAmount: (fs.total_current_investments * (pct.equity || 60)) / 100,
      instruments: [
        {
          name: 'Nifty 50 & Nifty Next 50 Index Funds',
          tag: 'Large Cap Core (40%)',
          desc: 'Low expense ratio, reliable foundation tracking top 100 blue chips.',
          icon: '🏢',
        },
        {
          name: 'Flexi-Cap & Multi-Cap Mutual Funds',
          tag: 'Dynamic Allocation (35%)',
          desc: 'Unconstrained mandate allowing managers to navigate market opportunities.',
          icon: '🚀',
        },
        {
          name: 'Mid-Cap Quality Growth Funds',
          tag: 'Alpha Booster (25%)',
          desc: 'Higher growth potential for long-term multi-year compounding.',
          icon: '📈',
        },
      ],
    },
    Debt: {
      title: 'Debt & Fixed Income (Capital Stability)',
      share: pct.debt || 30,
      targetAmount: (fs.total_current_investments * (pct.debt || 30)) / 100,
      instruments: [
        {
          name: 'Corporate Bond Funds & Banking PSU Debt',
          tag: 'High Credit Quality (50%)',
          desc: 'AAA-rated instruments with predictable accrual yields and low credit risk.',
          icon: '🏛️',
        },
        {
          name: 'Public Provident Fund (PPF) / EPF / VPF',
          tag: 'Tax-Free Sovereign (30%)',
          desc: 'Section 80C EEE status with risk-free government guarantee.',
          icon: '🛡️',
        },
        {
          name: 'Short Duration Debt & Arbitrage Funds',
          tag: 'Moderate Duration (20%)',
          desc: 'Provides liquidity cushion without interest-rate volatility.',
          icon: '⚖️',
        },
      ],
    },
    Gold: {
      title: 'Gold & Precious Metals (Macro Hedge)',
      share: pct.gold || 5,
      targetAmount: (fs.total_current_investments * (pct.gold || 5)) / 100,
      instruments: [
        {
          name: 'Sovereign Gold Bonds (SGB)',
          tag: 'Best Vehicle (70%)',
          desc: '2.5% annual interest + capital gains tax exemption at maturity.',
          icon: '🪙',
        },
        {
          name: 'Gold ETFs & Gold Mutual Funds',
          tag: 'High Liquidity (30%)',
          desc: 'Instant demat liquidity tracking 99.5% pure physical gold prices.',
          icon: '📦',
        },
      ],
    },
    Cash: {
      title: 'Cash & Liquid Buffer (Safety Reserve)',
      share: pct.cash || 5,
      targetAmount: (fs.total_current_investments * (pct.cash || 5)) / 100,
      instruments: [
        {
          name: 'Overnight & Liquid Mutual Funds',
          tag: 'Instant Access (60%)',
          desc: 'Same-day / T+1 redemption for unexpected short-term needs.',
          icon: '💧',
        },
        {
          name: 'High-Interest Savings Account',
          tag: 'Daily Buffer (40%)',
          desc: 'Immediate operational cash buffer for monthly outlays.',
          icon: '🏦',
        },
      ],
    },
  }

  return (
    <AppLayout>
      {/* Header Banner with AI Persona */}
      <div className="relative overflow-hidden rounded-2xl bg-gradient-to-r from-brand-900 via-slate-900 to-brand-950 p-6 text-white mb-6 shadow-xl border border-brand-700/40">
        <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
          <div className="flex items-center gap-4">
            <div className="h-14 w-14 rounded-2xl bg-brand-500/20 border border-brand-400/40 flex items-center justify-center text-3xl shadow-inner shrink-0">
              🤖
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h1 className="text-2xl font-black tracking-tight">InvestWise AI Advisor</h1>
                <span className="px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-brand-400/20 text-brand-300 border border-brand-400/30">
                  {source === 'llm' ? '✨ LLM Explainer Active' : '⚙️ Deterministic Rule Engine'}
                </span>
              </div>
              <p className="text-xs text-brand-200/80 mt-1 max-w-2xl">
                Translating your numbers into visual wealth trajectories, tailored asset allocations, and prioritized action steps.
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={() => fetchExplanation(plan.plan_id)}
              disabled={loadingExplanation}
              className="px-3.5 py-2 rounded-xl bg-white/10 hover:bg-white/20 text-xs font-semibold backdrop-blur transition border border-white/10 flex items-center gap-1.5 shadow-sm"
            >
              <span>{loadingExplanation ? '⏳ Analyzing…' : '🔄 Refresh Analysis'}</span>
            </button>
          </div>
        </div>

        {/* AI Quick Speech Bubble */}
        <div className="mt-4 p-3.5 rounded-xl bg-white/5 border border-white/10 backdrop-blur text-xs text-slate-200 flex items-start gap-2.5">
          <span className="text-lg shrink-0">💡</span>
          <div>
            <strong className="text-brand-300">InvestWise AI Advisor Key Takeaway: </strong>
            You are operating with a <strong>{fs.savings_rate}% savings rate</strong> and generating{' '}
            <strong className={fs.monthly_surplus >= 0 ? 'text-emerald-300' : 'text-rose-300'}>
              {fmt(fs.monthly_surplus)} monthly investable surplus
            </strong>
            . Your strategic allocation is balanced at{' '}
            <strong>
              {pct.equity}% Equity / {pct.debt}% Debt / {pct.gold}% Gold
            </strong>
            , optimized for your <strong>{rr.years_remaining} year runway</strong> to retirement.
          </div>
        </div>
      </div>

      {/* Interactive Tabs */}
      <div className="flex items-center gap-2 border-b border-slate-200 dark:border-ink-700 mb-6 pb-2 overflow-x-auto">
        <button
          onClick={() => setActiveTab('journey')}
          className={`px-4 py-2 rounded-xl text-xs font-bold transition flex items-center gap-1.5 shrink-0 ${
            activeTab === 'journey'
              ? 'bg-brand-600 text-white shadow-sm'
              : 'text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-ink-700'
          }`}
        >
          <span>🗺️ Wealth Trajectory & Milestones</span>
        </button>
        <button
          onClick={() => setActiveTab('allocation')}
          className={`px-4 py-2 rounded-xl text-xs font-bold transition flex items-center gap-1.5 shrink-0 ${
            activeTab === 'allocation'
              ? 'bg-brand-600 text-white shadow-sm'
              : 'text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-ink-700'
          }`}
        >
          <span>📊 Asset Allocation & Fund Blueprint</span>
        </button>
        <button
          onClick={() => setActiveTab('health')}
          className={`px-4 py-2 rounded-xl text-xs font-bold transition flex items-center gap-1.5 shrink-0 ${
            activeTab === 'health'
              ? 'bg-brand-600 text-white shadow-sm'
              : 'text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-ink-700'
          }`}
        >
          <span>🛡️ Financial Health Radar</span>
        </button>
        <button
          onClick={() => setActiveTab('cashflow')}
          className={`px-4 py-2 rounded-xl text-xs font-bold transition flex items-center gap-1.5 shrink-0 ${
            activeTab === 'cashflow'
              ? 'bg-brand-600 text-white shadow-sm'
              : 'text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-ink-700'
          }`}
        >
          <span>💵 Cash Flow Blueprint</span>
        </button>
        <button
          onClick={() => setActiveTab('actions')}
          className={`px-4 py-2 rounded-xl text-xs font-bold transition flex items-center gap-1.5 shrink-0 ${
            activeTab === 'actions'
              ? 'bg-brand-600 text-white shadow-sm'
              : 'text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-ink-700'
          }`}
        >
          <span>🎯 Prioritized Action Roadmap</span>
        </button>
        <button
          onClick={() => setActiveTab('full_text')}
          className={`px-4 py-2 rounded-xl text-xs font-bold transition flex items-center gap-1.5 shrink-0 ${
            activeTab === 'full_text'
              ? 'bg-brand-600 text-white shadow-sm'
              : 'text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-ink-700'
          }`}
        >
          <span>📜 Full AI Narrative</span>
        </button>
      </div>

      {/* ========================================================================= */}
      {/* TAB 1: WEALTH TRAJECTORY & 4-STAGE MILESTONES */}
      {/* ========================================================================= */}
      {activeTab === 'journey' && (
        <div className="space-y-6">
          {/* Interactive Multi-Horizon Wealth Compounding Trajectory Chart */}
          <div className="card p-5">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-4 border-b border-slate-100 dark:border-ink-700 pb-3">
              <div>
                <div className="flex items-center gap-2">
                  <h3 className="font-bold text-base text-slate-900 dark:text-white flex items-center gap-1.5">
                    <span>📈</span> Multi-Horizon Wealth Compounding Trajectory
                  </h3>
                  <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-brand-100 dark:bg-brand-950 text-brand-800 dark:text-brand-300">
                    Age {rr.current_age} → {rr.retirement_age}
                  </span>
                </div>
                <p className="text-xs text-slate-500 mt-0.5">
                  Cumulative Monthly SIP Invested ({fmt(Math.max(0, fs.monthly_surplus))}/mo) vs Projected Wealth Growth with Compounding
                </p>
              </div>
              <div className="flex items-center gap-3 text-xs font-bold">
                <span className="flex items-center gap-1.5 text-emerald-600">
                  <span className="h-3 w-3 rounded-full bg-emerald-500 inline-block" />
                  Projected Wealth
                </span>
                <span className="flex items-center gap-1.5 text-blue-600">
                  <span className="h-3 w-3 rounded-full bg-blue-500 inline-block" />
                  Invested Principal
                </span>
              </div>
            </div>

            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={trajectoryData} margin={{ top: 10, right: 10, left: 10, bottom: 0 }}>
                  <defs>
                    <linearGradient id="colorTrajectoryWealth" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#20ab6d" stopOpacity={0.4} />
                      <stop offset="95%" stopColor="#20ab6d" stopOpacity={0.0} />
                    </linearGradient>
                    <linearGradient id="colorTrajectoryPrincipal" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3} />
                      <stop offset="95%" stopColor="#3b82f6" stopOpacity={0.0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" opacity={0.25} />
                  <XAxis dataKey="age" tick={{ fontSize: 11 }} />
                  <YAxis tick={{ fontSize: 10 }} tickFormatter={(v) => `₹${(v / 100000).toFixed(0)}L`} />
                  <Tooltip
                    formatter={(v: number, name: string) => [
                      fmt(v),
                      name === 'projected' ? 'Projected Total Wealth' : 'Principal Invested',
                    ]}
                  />
                  <Area
                    type="monotone"
                    dataKey="projected"
                    name="projected"
                    stroke="#20ab6d"
                    strokeWidth={3}
                    fillOpacity={1}
                    fill="url(#colorTrajectoryWealth)"
                  />
                  <Area
                    type="monotone"
                    dataKey="invested"
                    name="invested"
                    stroke="#3b82f6"
                    strokeWidth={2}
                    fillOpacity={1}
                    fill="url(#colorTrajectoryPrincipal)"
                  />
                </AreaChart>
              </ResponsiveContainer>
            </div>

            {/* Target Corpus Callout Footer */}
            <div className="grid sm:grid-cols-3 gap-3 mt-4 pt-3 border-t border-slate-100 dark:border-ink-700 text-xs">
              <div>
                <span className="text-slate-500">Retirement Target:</span>
                <span className="font-bold font-mono text-slate-800 dark:text-slate-200 block text-sm">
                  {fmt(rr.retirement_corpus_target)}
                </span>
              </div>
              <div>
                <span className="text-slate-500">Current Projected at Ret.:</span>
                <span className="font-bold font-mono text-emerald-600 block text-sm">
                  {fmt(rr.current_projected_corpus)}
                </span>
              </div>
              <div>
                <span className="text-slate-500">Retirement Readiness:</span>
                <span className="font-bold text-sm text-brand-600 block">
                  {rr.retirement_readiness_percentage}% Ready
                </span>
              </div>
            </div>
          </div>

          {/* 4-Stage Pictorial Infographic Cards */}
          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {/* Stage 1: Safety Shield */}
            <div className="card p-4 border-t-4 border-t-emerald-500 flex flex-col justify-between relative overflow-hidden">
              <div>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-2xl">🛡️</span>
                  <span
                    className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                      ef.is_adequate ? 'bg-emerald-100 text-emerald-800' : 'bg-amber-100 text-amber-800'
                    }`}
                  >
                    {ef.is_adequate ? 'Adequate' : 'Building'}
                  </span>
                </div>
                <h3 className="font-bold text-sm text-slate-900 dark:text-white">1. Safety Shield</h3>
                <p className="text-xs text-slate-500 mt-1">Emergency Fund</p>
                <div className="my-3">
                  <div className="flex justify-between text-xs font-mono font-bold mb-1">
                    <span>{fmt(ef.current_emergency_fund)}</span>
                    <span className="text-slate-400">Target: {fmt(ef.emergency_fund_target)}</span>
                  </div>
                  <div className="h-2 w-full bg-slate-100 dark:bg-ink-700 rounded-full overflow-hidden">
                    <div
                      className={`h-full ${ef.is_adequate ? 'bg-emerald-500' : 'bg-amber-500'}`}
                      style={{
                        width: `${Math.min(100, (ef.current_emergency_fund / Math.max(1, ef.emergency_fund_target)) * 100)}%`,
                      }}
                    />
                  </div>
                </div>
              </div>
              <p className="text-[11px] text-slate-500 dark:text-slate-400 mt-2">
                {ef.is_adequate
                  ? '✅ 6 months living expenses safely locked in liquid assets.'
                  : `⚠️ Gap of ${fmt(ef.emergency_fund_gap)} to cover unexpected emergencies.`}
              </p>
            </div>

            {/* Stage 2: Debt Health */}
            <div className="card p-4 border-t-4 border-t-blue-500 flex flex-col justify-between">
              <div>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-2xl">⚖️</span>
                  <span
                    className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                      fs.debt_classification === 'Dangerous'
                        ? 'bg-rose-100 text-rose-800'
                        : fs.debt_classification === 'High'
                        ? 'bg-amber-100 text-amber-800'
                        : 'bg-emerald-100 text-emerald-800'
                    }`}
                  >
                    {fs.debt_classification || 'Healthy'}
                  </span>
                </div>
                <h3 className="font-bold text-sm text-slate-900 dark:text-white">2. Debt & Cashflow</h3>
                <p className="text-xs text-slate-500 mt-1">Debt-to-Income Ratio</p>
                <div className="my-3">
                  <div className="text-2xl font-black font-mono text-slate-900 dark:text-white">
                    {fs.debt_to_income_ratio}%
                  </div>
                  <p className="text-[10px] text-slate-400 mt-0.5">Total EMI: {fmt(fs.total_monthly_emi)}/mo</p>
                </div>
              </div>
              <p className="text-[11px] text-slate-500 dark:text-slate-400 mt-2">
                {fs.debt_to_income_ratio <= 35
                  ? '✅ Debt load is within healthy borrowing guidelines (<35%).'
                  : '⚠️ High EMI burden consuming investable surplus.'}
              </p>
            </div>

            {/* Stage 3: Wealth Engine */}
            <div className="card p-4 border-t-4 border-t-purple-500 flex flex-col justify-between">
              <div>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-2xl">🚀</span>
                  <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-purple-100 text-purple-800">
                    {pct.equity}% Equity
                  </span>
                </div>
                <h3 className="font-bold text-sm text-slate-900 dark:text-white">3. Wealth Engine</h3>
                <p className="text-xs text-slate-500 mt-1">Monthly Investable Surplus</p>
                <div className="my-3">
                  <div className="text-2xl font-black font-mono text-emerald-600">
                    {fmt(Math.max(0, fs.monthly_surplus))}
                  </div>
                  <p className="text-[10px] text-slate-400 mt-0.5">Savings Rate: {fs.savings_rate}%</p>
                </div>
              </div>
              <p className="text-[11px] text-slate-500 dark:text-slate-400 mt-2">
                Compound systematically through SIPs into low-cost index & consistent flexi-cap funds.
              </p>
            </div>

            {/* Stage 4: Golden Horizon */}
            <div className="card p-4 border-t-4 border-t-amber-500 flex flex-col justify-between">
              <div>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-2xl">🏖️</span>
                  <span
                    className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                      rr.retirement_readiness_percentage >= 75
                        ? 'bg-emerald-100 text-emerald-800'
                        : 'bg-amber-100 text-amber-800'
                    }`}
                  >
                    {rr.retirement_readiness_percentage}% Ready
                  </span>
                </div>
                <h3 className="font-bold text-sm text-slate-900 dark:text-white">4. Golden Horizon</h3>
                <p className="text-xs text-slate-500 mt-1">Retirement Target</p>
                <div className="my-3">
                  <div className="text-2xl font-black font-mono text-amber-600">
                    {fmt(rr.retirement_corpus_target)}
                  </div>
                  <p className="text-[10px] text-slate-400 mt-0.5">{rr.years_remaining} years to target retirement</p>
                </div>
              </div>
              <p className="text-[11px] text-slate-500 dark:text-slate-400 mt-2">
                Required monthly SIP: <strong>{fmt(rr.monthly_sip_required)}</strong>.
              </p>
            </div>
          </div>

          {/* Interactive What-If SIP Power Booster Widget */}
          <div className="card p-5 bg-gradient-to-r from-brand-900/10 via-brand-500/5 to-transparent border-brand-200 dark:border-brand-900">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div>
                <h3 className="font-bold text-sm text-slate-900 dark:text-white flex items-center gap-1.5">
                  <span>⚡</span> Interactive Compounding Booster: What If You Save More?
                </h3>
                <p className="text-xs text-slate-500 mt-0.5">
                  See the explosive impact of adding a modest extra SIP per month over {rr.years_remaining} years.
                </p>
              </div>
              <div className="flex items-center gap-2">
                {[2000, 5000, 10000].map((amt) => (
                  <button
                    key={amt}
                    onClick={() => setWhatIfExtraSIP(amt)}
                    className={`px-3 py-1 rounded-lg text-xs font-bold transition ${
                      whatIfExtraSIP === amt
                        ? 'bg-brand-600 text-white shadow-sm'
                        : 'bg-white dark:bg-ink-700 text-slate-700 dark:text-slate-200 border border-slate-200 dark:border-ink-600'
                    }`}
                  >
                    +₹{(amt / 1000).toFixed(0)}k/mo
                  </button>
                ))}
              </div>
            </div>

            <div className="mt-3 pt-3 border-t border-brand-200/50 dark:border-brand-900/40 flex items-center justify-between text-xs">
              <span>
                Adding <strong>{fmt(whatIfExtraSIP)}/month</strong> generates an additional projected wealth of:
              </span>
              <span className="text-lg font-black font-mono text-emerald-600 dark:text-emerald-400">
                +{fmt(extraWealthResult)}
              </span>
            </div>
          </div>
        </div>
      )}

      {/* ========================================================================= */}
      {/* TAB 2: PICTORIAL ASSET ALLOCATION & FUND BLUEPRINT */}
      {/* ========================================================================= */}
      {activeTab === 'allocation' && (
        <div className="space-y-6">
          <div className="grid lg:grid-cols-2 gap-6">
            {/* Visual Donut Chart */}
            <div className="card flex flex-col justify-between p-5">
              <div>
                <div className="flex items-center justify-between mb-2">
                  <h3 className="font-bold text-sm text-slate-900 dark:text-white flex items-center gap-1.5">
                    <span>🎯</span> Target Strategic Asset Allocation
                  </h3>
                  <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-brand-100 text-brand-800">
                    {alloc.risk_tolerance || 'Moderate'} Profile
                  </span>
                </div>
                <p className="text-xs text-slate-500 mb-4">
                  Optimized for risk-adjusted returns and inflation-beating compounding
                </p>

                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie
                        data={allocData}
                        cx="50%"
                        cy="50%"
                        innerRadius={65}
                        outerRadius={95}
                        paddingAngle={4}
                        dataKey="value"
                      >
                        {allocData.map((entry) => (
                          <Cell key={`cell-${entry.name}`} fill={ALLOC_COLORS[entry.name] || '#20ab6d'} />
                        ))}
                      </Pie>
                      <Tooltip formatter={(value: number) => [`${value}%`, 'Target Allocation']} />
                      <Legend />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
              </div>

              <div className="text-center pt-2 text-xs text-slate-400 border-t border-slate-100 dark:border-ink-700">
                Click an asset class on the right to view recommended instrument categories.
              </div>
            </div>

            {/* Pictorial Asset Role Cards */}
            <div className="space-y-3">
              {allocData.map((item) => {
                const isSelected = selectedAssetDetail === item.name
                return (
                  <div
                    key={item.name}
                    onClick={() => setSelectedAssetDetail(item.name)}
                    className={`card p-4 border-l-4 flex items-center justify-between gap-3 transition cursor-pointer hover:shadow-md ${
                      isSelected
                        ? 'ring-2 ring-brand-500 bg-brand-50/20 dark:bg-brand-950/20'
                        : 'hover:border-brand-400'
                    }`}
                    style={{ borderLeftColor: ALLOC_COLORS[item.name] || '#20ab6d' }}
                  >
                    <div className="flex items-center gap-3">
                      <span className="text-2xl p-2 rounded-xl bg-slate-100 dark:bg-ink-700 shrink-0">
                        {item.icon}
                      </span>
                      <div>
                        <div className="flex items-center gap-2">
                          <h4 className="font-bold text-sm text-slate-900 dark:text-white">{item.name}</h4>
                          <span className="px-2 py-0.2 rounded text-[10px] font-mono font-bold bg-slate-100 dark:bg-ink-700">
                            {item.value}%
                          </span>
                        </div>
                        <p className="text-xs text-slate-500 mt-0.5">{item.desc}</p>
                      </div>
                    </div>
                    <div className="text-right shrink-0">
                      <span className="text-xs font-bold font-mono text-slate-700 dark:text-slate-200">
                        {fmt((fs.total_current_investments * item.value) / 100)}
                      </span>
                      <span className="text-[10px] text-slate-400 block">Target Value</span>
                    </div>
                  </div>
                )
              })}
            </div>
          </div>

          {/* Interactive Drilldown: Specific Recommended Instrument Blueprint */}
          {selectedAssetDetail && assetBlueprintDetails[selectedAssetDetail] && (
            <div className="card p-5 border-t-4 border-t-brand-500">
              <div className="flex items-center justify-between mb-3 border-b border-slate-100 dark:border-ink-700 pb-2">
                <div>
                  <h3 className="font-bold text-sm text-slate-900 dark:text-white flex items-center gap-2">
                    <span>🔍</span> {assetBlueprintDetails[selectedAssetDetail].title}
                  </h3>
                  <p className="text-xs text-slate-500">
                    Recommended fund and instrument categories for your {selectedAssetDetail} allocation
                  </p>
                </div>
                <span className="px-2.5 py-1 rounded-lg text-xs font-bold bg-brand-50 dark:bg-brand-950 text-brand-700 dark:text-brand-300">
                  {assetBlueprintDetails[selectedAssetDetail].share}% Total Allocation
                </span>
              </div>

              <div className="grid sm:grid-cols-3 gap-4 mt-4">
                {assetBlueprintDetails[selectedAssetDetail].instruments.map((ins, idx) => (
                  <div
                    key={idx}
                    className="p-4 rounded-xl bg-slate-50 dark:bg-ink-700/60 border border-slate-200 dark:border-ink-600 flex flex-col justify-between"
                  >
                    <div>
                      <div className="flex items-center gap-2 mb-1.5">
                        <span className="text-xl">{ins.icon}</span>
                        <h4 className="font-bold text-xs text-slate-900 dark:text-white">{ins.name}</h4>
                      </div>
                      <span className="inline-block px-2 py-0.5 rounded text-[10px] font-bold bg-white dark:bg-ink-800 text-brand-700 dark:text-brand-300 border border-slate-200 dark:border-ink-600 mb-2">
                        {ins.tag}
                      </span>
                      <p className="text-[11px] text-slate-500 leading-relaxed">{ins.desc}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* ========================================================================= */}
      {/* TAB 3: FINANCIAL HEALTH RADAR & DIAGNOSTICS */}
      {/* ========================================================================= */}
      {activeTab === 'health' && (
        <div className="space-y-6">
          <div className="grid lg:grid-cols-3 gap-6">
            {/* Overall Grade Card */}
            <div className="card p-6 flex flex-col justify-between text-center bg-gradient-to-br from-white via-slate-50/50 to-brand-50/20 dark:from-ink-800 dark:to-brand-950/20">
              <div>
                <span className="text-xs font-bold uppercase tracking-wider text-slate-500">
                  Overall Health Score
                </span>
                <div className="my-4">
                  <span className="text-6xl font-black font-mono text-emerald-600 dark:text-emerald-400">
                    {hs.financial_health_score}
                  </span>
                  <span className="text-slate-400 text-xl font-bold">/100</span>
                </div>
                <span className="px-3 py-1 rounded-full text-xs font-bold bg-emerald-100 dark:bg-emerald-950 text-emerald-800 dark:text-emerald-300 inline-block">
                  Grade: {hs.financial_health_grade}
                </span>
              </div>
              <p className="text-xs text-slate-500 mt-4">
                Calibrated across emergency buffers, debt ratio, savings discipline, and retirement preparedness.
              </p>
            </div>

            {/* Scorecard Diagnostics Breakdown */}
            <div className="lg:col-span-2 card p-5 space-y-4">
              <h3 className="font-bold text-sm text-slate-900 dark:text-white flex items-center gap-1.5">
                <span>🛡️</span> Multi-Metric Diagnostic Scorecard
              </h3>

              {/* Metric 1: Emergency Fund Shield */}
              <div className="space-y-1">
                <div className="flex justify-between text-xs">
                  <span className="font-medium text-slate-700 dark:text-slate-300">
                    Emergency Fund Shield (Target: 6 months)
                  </span>
                  <span className="font-bold text-slate-900 dark:text-white">
                    {Math.min(100, Math.round((ef.current_emergency_fund / Math.max(1, ef.emergency_fund_target)) * 100))}%
                  </span>
                </div>
                <div className="h-2.5 w-full bg-slate-100 dark:bg-ink-700 rounded-full overflow-hidden">
                  <div
                    className={`h-full ${ef.is_adequate ? 'bg-emerald-500' : 'bg-amber-500'}`}
                    style={{
                      width: `${Math.min(100, (ef.current_emergency_fund / Math.max(1, ef.emergency_fund_target)) * 100)}%`,
                    }}
                  />
                </div>
              </div>

              {/* Metric 2: Debt-to-Income Sustainability */}
              <div className="space-y-1">
                <div className="flex justify-between text-xs">
                  <span className="font-medium text-slate-700 dark:text-slate-300">
                    Debt Sustainability (Current DTI: {fs.debt_to_income_ratio}% vs &lt;35% Benchmark)
                  </span>
                  <span className="font-bold text-slate-900 dark:text-white">
                    {fs.debt_to_income_ratio <= 35 ? 'Healthy' : 'High'}
                  </span>
                </div>
                <div className="h-2.5 w-full bg-slate-100 dark:bg-ink-700 rounded-full overflow-hidden">
                  <div
                    className={`h-full ${
                      fs.debt_to_income_ratio <= 35 ? 'bg-emerald-500' : 'bg-rose-500'
                    }`}
                    style={{
                      width: `${Math.min(100, Math.max(10, 100 - fs.debt_to_income_ratio))}%`,
                    }}
                  />
                </div>
              </div>

              {/* Metric 3: Savings Rate Discipline */}
              <div className="space-y-1">
                <div className="flex justify-between text-xs">
                  <span className="font-medium text-slate-700 dark:text-slate-300">
                    Savings Power (Current: {fs.savings_rate}% vs 20%+ Target)
                  </span>
                  <span className="font-bold text-slate-900 dark:text-white">
                    {Math.min(100, Math.round((fs.savings_rate / 20) * 100))}% of Goal
                  </span>
                </div>
                <div className="h-2.5 w-full bg-slate-100 dark:bg-ink-700 rounded-full overflow-hidden">
                  <div
                    className={`h-full ${fs.savings_rate >= 20 ? 'bg-emerald-500' : 'bg-amber-500'}`}
                    style={{ width: `${Math.min(100, (fs.savings_rate / 30) * 100)}%` }}
                  />
                </div>
              </div>

              {/* Metric 4: Retirement Readiness */}
              <div className="space-y-1">
                <div className="flex justify-between text-xs">
                  <span className="font-medium text-slate-700 dark:text-slate-300">
                    Retirement Readiness Horizon
                  </span>
                  <span className="font-bold text-slate-900 dark:text-white">
                    {rr.retirement_readiness_percentage}%
                  </span>
                </div>
                <div className="h-2.5 w-full bg-slate-100 dark:bg-ink-700 rounded-full overflow-hidden">
                  <div
                    className={`h-full ${
                      rr.retirement_readiness_percentage >= 75 ? 'bg-emerald-500' : 'bg-blue-500'
                    }`}
                    style={{ width: `${Math.min(100, rr.retirement_readiness_percentage)}%` }}
                  />
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* ========================================================================= */}
      {/* TAB 4: MONTHLY CASH FLOW BLUEPRINT */}
      {/* ========================================================================= */}
      {activeTab === 'cashflow' && (
        <div className="space-y-6">
          <div className="grid lg:grid-cols-2 gap-6">
            {/* Cash Flow Distribution Chart */}
            <div className="card p-5">
              <div className="flex items-center justify-between mb-3">
                <div className="flex items-center gap-2">
                  <span className="text-lg">💵</span>
                  <div>
                    <h3 className="font-bold text-sm text-slate-900 dark:text-white">Monthly Cash Flow Blueprint</h3>
                    <p className="text-xs text-slate-500">Income distribution and investable surplus</p>
                  </div>
                </div>
                <span className="text-xs font-mono font-bold text-emerald-600 bg-emerald-50 dark:bg-emerald-950 px-2 py-0.5 rounded">
                  {fs.savings_rate}% Saved
                </span>
              </div>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={cashflowData} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" opacity={0.3} />
                    <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                    <YAxis tick={{ fontSize: 10 }} tickFormatter={(v) => `₹${(v / 1000).toFixed(0)}k`} />
                    <Tooltip formatter={(v: number) => [fmt(v), 'Amount']} />
                    <Bar dataKey="amount" radius={[6, 6, 0, 0]}>
                      {cashflowData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.fill} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Strategic Anchor vs Market Context */}
            <div className="card p-5 flex flex-col justify-between">
              <div>
                <div className="flex items-center justify-between mb-3 border-b border-slate-100 dark:border-ink-700 pb-2">
                  <div className="flex items-center gap-2">
                    <span className="text-lg">🧭</span>
                    <h3 className="font-bold text-sm text-slate-900 dark:text-white">
                      Strategic Anchor vs Market Context
                    </h3>
                  </div>
                  <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-brand-100 text-brand-800">
                    Regime: {mc.market_regime || 'Cautiously Bullish'}
                  </span>
                </div>

                <div className="space-y-3 text-xs">
                  {/* Strategic Anchor */}
                  <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-ink-700/50 border border-slate-100 dark:border-ink-700">
                    <div className="flex items-center gap-2 mb-1">
                      <span className="text-base">⚓</span>
                      <span className="font-bold text-slate-900 dark:text-white">
                        Strategic Long-Term Anchor (Fixed on Goals)
                      </span>
                    </div>
                    <p className="text-slate-600 dark:text-slate-300 text-[11px] leading-relaxed">
                      Your asset allocation ({pct.equity}% Equity / {pct.debt}% Debt / {pct.gold}% Gold) is calibrated strictly to your{' '}
                      <strong>{rr.years_remaining} year horizon</strong> and risk profile. It is immune to daily market chatter.
                    </p>
                  </div>

                  {/* Tactical Market Weather */}
                  <div className="p-3.5 rounded-xl bg-brand-50/50 dark:bg-brand-950/30 border border-brand-100 dark:border-brand-900">
                    <div className="flex items-center gap-2 mb-1">
                      <span className="text-base">🌦️</span>
                      <span className="font-bold text-brand-900 dark:text-brand-300">
                        Current Market Weather (Secondary Context)
                      </span>
                    </div>
                    <p className="text-slate-600 dark:text-slate-300 text-[11px] leading-relaxed">
                      Sentiment is <strong>{mc.sentiment || 'Positive'}</strong>. Use market dips to systematically average into quality index and flexi-cap funds. Never pause SIPs due to temporary volatility.
                    </p>
                  </div>
                </div>
              </div>

              {/* Health Score Banner */}
              <div className="mt-4 pt-3 border-t border-slate-100 dark:border-ink-700 flex items-center justify-between">
                <span className="text-xs text-slate-500">Overall Financial Health:</span>
                <span className="font-bold text-sm text-emerald-600 font-mono">
                  {hs.financial_health_score}/100 ({hs.financial_health_grade})
                </span>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* ========================================================================= */}
      {/* TAB 5: PRIORITIZED ACTION ROADMAP */}
      {/* ========================================================================= */}
      {activeTab === 'actions' && (
        <div className="space-y-4">
          <div className="flex items-center justify-between mb-2">
            <div>
              <h2 className="text-base font-bold text-slate-900 dark:text-white">
                Prioritized Action Roadmap
              </h2>
              <p className="text-xs text-slate-500">
                Actionable step-by-step roadmap to achieve optimal financial health and goal execution
              </p>
            </div>
            <span className="text-xs font-mono px-2.5 py-1 rounded bg-slate-100 dark:bg-ink-700 font-bold">
              {Object.values(completedActions).filter(Boolean).length} / {actions.length} Completed
            </span>
          </div>

          <div className="space-y-3">
            {actions.map((act, idx) => {
              const isCritical = act.priority === 'Critical'
              const isHigh = act.priority === 'High'
              const isDone = !!completedActions[idx]
              const badgeBg = isCritical
                ? 'bg-rose-100 text-rose-800 dark:bg-rose-950 dark:text-rose-300'
                : isHigh
                ? 'bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-300'
                : 'bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300'
              const icon = isCritical ? '🚨' : isHigh ? '⚡' : '💡'

              return (
                <div
                  key={idx}
                  className={`card p-4 flex flex-col md:flex-row items-start md:items-center justify-between gap-4 transition-all ${
                    isDone ? 'opacity-60 bg-slate-50 dark:bg-ink-900/40 border-slate-200' : 'hover:border-brand-400'
                  }`}
                >
                  <div className="flex items-start gap-3.5">
                    <div className="h-10 w-10 rounded-xl bg-slate-100 dark:bg-ink-700 flex items-center justify-center text-xl shrink-0">
                      {isDone ? '✅' : icon}
                    </div>
                    <div>
                      <div className="flex items-center gap-2 mb-1 flex-wrap">
                        <span className="text-xs font-bold font-mono text-slate-400">Step {idx + 1}</span>
                        <h4
                          className={`font-bold text-sm ${
                            isDone ? 'line-through text-slate-500' : 'text-slate-900 dark:text-white'
                          }`}
                        >
                          {act.title}
                        </h4>
                        <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${badgeBg}`}>
                          {act.priority}
                        </span>
                      </div>
                      <p className="text-xs text-slate-600 dark:text-slate-300 leading-relaxed">
                        {act.recommended_action || act.explanation}
                      </p>
                    </div>
                  </div>

                  <button
                    onClick={() => toggleActionDone(idx)}
                    className={`text-xs px-3.5 py-1.5 rounded-xl font-bold transition shrink-0 self-end md:self-auto ${
                      isDone
                        ? 'bg-slate-200 dark:bg-ink-700 text-slate-700 dark:text-slate-300'
                        : 'bg-brand-50 dark:bg-brand-950/50 text-brand-700 dark:text-brand-300 border border-brand-200 dark:border-brand-800'
                    }`}
                  >
                    {isDone ? 'Completed' : 'Mark as Done'}
                  </button>
                </div>
              )
            })}
          </div>
        </div>
      )}

      {/* ========================================================================= */}
      {/* TAB 6: FULL AI WRITTEN NARRATIVE */}
      {/* ========================================================================= */}
      {activeTab === 'full_text' && (
        <div className="card p-6">
          <div className="flex items-center justify-between mb-4 border-b border-slate-100 dark:border-ink-700 pb-3">
            <span className="badge bg-brand-50 text-brand-700 dark:bg-brand-950 dark:text-brand-300">
              {source === 'llm' ? '✨ Natural Language AI Explanation' : '⚙️ Rule-Based Financial Walkthrough'}
            </span>
            <button
              onClick={() => fetchExplanation(plan.plan_id)}
              disabled={loadingExplanation}
              className="btn-secondary text-xs"
            >
              {loadingExplanation ? 'Regenerating…' : 'Regenerate Narrative'}
            </button>
          </div>

          <div className="prose prose-sm max-w-none dark:prose-invert whitespace-pre-wrap text-slate-700 dark:text-slate-200 leading-relaxed font-sans">
            {explanation || 'Generating explanation…'}
          </div>
        </div>
      )}

      {/* User Feedback & Rating Box */}
      <div className="mt-8 p-4 rounded-2xl bg-slate-50 dark:bg-ink-800 border border-slate-200 dark:border-ink-700 flex flex-col sm:flex-row items-center justify-between gap-3">
        <div>
          <p className="text-xs font-bold text-slate-900 dark:text-white">Was this AI Advice clear and helpful?</p>
          <p className="text-[11px] text-slate-500">Your rating helps calibrate our deterministic accuracy validation</p>
        </div>
        <div className="flex items-center gap-2">
          {[1, 2, 3, 4, 5].map((star) => (
            <button
              key={star}
              onClick={() => handleFeedback(star)}
              className={`text-lg transition hover:scale-110 ${feedbackRating >= star ? 'opacity-100' : 'opacity-30'}`}
            >
              ⭐
            </button>
          ))}
          {feedbackSubmitted && (
            <span className="text-xs font-bold text-emerald-600 ml-2">✓ Thank you!</span>
          )}
        </div>
      </div>
    </AppLayout>
  )
}

import React, { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import AppLayout from '../components/AppLayout'
import { profileApi, planApi } from '../services/api'
import type {
  DebtInput, FinancialProfileInput, InvestmentInput, RiskQuestionnaireAnswers,
} from '../types'

const TOTAL_STEPS = 7

const emptyState: FinancialProfileInput = {
  marital_status: 'single',
  dependents: 0,
  current_age: 30,
  retirement_age: 60,
  monthly_income: 0,
  additional_income: 0,
  income_stability: 'stable',
  essential_expenses: 0,
  lifestyle_expenses: 0,
  investments: [],
  current_emergency_fund: 0,
  debts: [],
  risk_tolerance: 'moderate',
  risk_questionnaire: {
    comfort_with_market_drops: 3,
    investment_time_horizon_years: 10,
    reaction_to_10pct_loss: 'hold',
    prior_investment_experience: 'some',
  },
}

const investmentCategories: { key: InvestmentInput['category']; label: string }[] = [
  { key: 'cash_savings', label: 'Cash Savings' },
  { key: 'fixed_deposit', label: 'Fixed Deposits' },
  { key: 'mutual_fund', label: 'Mutual Funds' },
  { key: 'stocks', label: 'Stocks' },
  { key: 'ppf_epf', label: 'PPF / EPF' },
  { key: 'gold', label: 'Gold' },
  { key: 'other', label: 'Other Investments' },
]

const debtTypes: { key: DebtInput['debt_type']; label: string }[] = [
  { key: 'home_loan', label: 'Home Loan' },
  { key: 'car_loan', label: 'Car Loan' },
  { key: 'education_loan', label: 'Education Loan' },
  { key: 'credit_card', label: 'Credit Card Debt' },
  { key: 'other', label: 'Other Loans' },
]

function StepIndicator({ current }: { current: number }) {
  return (
    <div className="flex items-center gap-2 mb-8 overflow-x-auto">
      {Array.from({ length: TOTAL_STEPS }, (_, i) => i + 1).map((step) => (
        <React.Fragment key={step}>
          <div
            className={`h-8 w-8 shrink-0 rounded-full flex items-center justify-center text-xs font-semibold ${
              step === current
                ? 'bg-brand-600 text-white'
                : step < current
                ? 'bg-brand-100 text-brand-700'
                : 'bg-slate-100 text-slate-400 dark:bg-ink-700'
            }`}
          >
            {step}
          </div>
          {step < TOTAL_STEPS && <div className={`h-0.5 w-6 shrink-0 ${step < current ? 'bg-brand-400' : 'bg-slate-200 dark:bg-ink-700'}`} />}
        </React.Fragment>
      ))}
    </div>
  )
}

export default function ProfileSetup() {
  const navigate = useNavigate()
  const [step, setStep] = useState(1)
  const [form, setForm] = useState<FinancialProfileInput>(emptyState)
  const [loading, setLoading] = useState(true)
  const [isExistingProfile, setIsExistingProfile] = useState(false)
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    let isMounted = true
    profileApi
      .get()
      .then((data) => {
        if (!isMounted || !data) return
        setIsExistingProfile(true)
        setForm({
          marital_status: data.marital_status || 'single',
          dependents: data.dependents ?? 0,
          current_age: data.current_age || 30,
          retirement_age: data.retirement_age || 60,
          monthly_income: data.monthly_income ?? 0,
          additional_income: data.additional_income ?? 0,
          income_stability: data.income_stability || 'stable',
          essential_expenses: data.essential_expenses ?? 0,
          lifestyle_expenses: data.lifestyle_expenses ?? 0,
          investments: data.investments || [],
          current_emergency_fund: data.current_emergency_fund ?? 0,
          debts: data.debts || [],
          risk_tolerance: data.risk_tolerance || 'moderate',
          risk_questionnaire: emptyState.risk_questionnaire,
        })
      })
      .catch(() => {
        // No existing profile found (404), start with default empty form
      })
      .finally(() => {
        if (isMounted) setLoading(false)
      })
    return () => {
      isMounted = false
    }
  }, [])

  const update = <K extends keyof FinancialProfileInput>(key: K, value: FinancialProfileInput[K]) =>
    setForm((f) => ({ ...f, [key]: value }))

  const updateInvestment = (category: InvestmentInput['category'], amount: number) => {
    setForm((f) => {
      const others = f.investments.filter((i) => i.category !== category)
      return { ...f, investments: amount > 0 ? [...others, { category, amount }] : others }
    })
  }

  const updateDebt = (debt_type: DebtInput['debt_type'], patch: Partial<DebtInput>) => {
    setForm((f) => {
      const existing = f.debts.find((d) => d.debt_type === debt_type)
      const merged: DebtInput = {
        debt_type,
        emi_amount: existing?.emi_amount ?? 0,
        outstanding_amount: existing?.outstanding_amount ?? 0,
        interest_rate: existing?.interest_rate ?? 0,
        ...patch,
      }
      const others = f.debts.filter((d) => d.debt_type !== debt_type)
      const hasValue = merged.emi_amount > 0 || merged.outstanding_amount > 0
      return { ...f, debts: hasValue ? [...others, merged] : others }
    })
  }

  const updateQuestionnaire = (patch: Partial<RiskQuestionnaireAnswers>) =>
    setForm((f) => ({ ...f, risk_questionnaire: { ...(f.risk_questionnaire as RiskQuestionnaireAnswers), ...patch } }))

  const validateStep = (): string | null => {
    if (step === 1) {
      if (form.current_age < 16 || form.current_age > 100) return 'Please enter a realistic current age.'
      if (form.retirement_age <= form.current_age) return 'Retirement age must be greater than current age.'
    }
    if (step === 2 && form.monthly_income < 0) return 'Income cannot be negative.'
    if (step === 3 && (form.essential_expenses < 0 || form.lifestyle_expenses < 0)) return 'Expenses cannot be negative.'
    return null
  }

  const next = () => {
    const err = validateStep()
    if (err) {
      setError(err)
      return
    }
    setError('')
    setStep((s) => Math.min(TOTAL_STEPS, s + 1))
  }
  const back = () => setStep((s) => Math.max(1, s - 1))

  const handleSubmit = async () => {
    setSaving(true)
    setError('')
    try {
      await profileApi.save(form)
      try {
        await planApi.generate()
      } catch {
        // Plan was already refreshed on backend or fallback
      }
      navigate('/dashboard')
    } catch (err: any) {
      setError(err?.response?.data?.detail || 'Could not save your profile. Please review your entries.')
    } finally {
      setSaving(false)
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

  return (
    <AppLayout>
      <div className="max-w-2xl mx-auto">
        <h1 className="text-2xl font-bold mb-1">
          {isExistingProfile ? 'Update Financial Profile' : 'Financial Profile Setup'}
        </h1>
        <p className="text-slate-500 mb-6">Step {step} of {TOTAL_STEPS}</p>
        <StepIndicator current={step} />

        {error && (
          <div className="mb-4 rounded-xl bg-red-50 text-red-700 text-sm px-4 py-3 border border-red-200">{error}</div>
        )}

        <div className="card space-y-5">
          {step === 1 && (
            <>
              <h2 className="font-semibold text-lg">Personal Information</h2>
              <div className="grid sm:grid-cols-2 gap-4">
                <div>
                  <label className="label">Marital Status</label>
                  <select className="input-field" value={form.marital_status} onChange={(e) => update('marital_status', e.target.value as any)}>
                    <option value="single">Single</option>
                    <option value="married">Married</option>
                    <option value="divorced">Divorced</option>
                    <option value="widowed">Widowed</option>
                  </select>
                </div>
                <div>
                  <label className="label">Number of Dependents</label>
                  <input
                    type="number"
                    min={0}
                    max={15}
                    placeholder="0"
                    className="input-field"
                    value={form.dependents || ''}
                    onChange={(e) => update('dependents', e.target.value === '' ? 0 : Number(e.target.value))}
                  />
                </div>
                <div>
                  <label className="label">Current Age</label>
                  <input
                    type="number"
                    min={16}
                    max={100}
                    placeholder="30"
                    className="input-field"
                    value={form.current_age || ''}
                    onChange={(e) => update('current_age', e.target.value === '' ? 0 : Number(e.target.value))}
                  />
                </div>
                <div>
                  <label className="label">Retirement Age</label>
                  <input
                    type="number"
                    min={18}
                    max={100}
                    placeholder="60"
                    className="input-field"
                    value={form.retirement_age || ''}
                    onChange={(e) => update('retirement_age', e.target.value === '' ? 0 : Number(e.target.value))}
                  />
                </div>
              </div>
            </>
          )}

          {step === 2 && (
            <>
              <h2 className="font-semibold text-lg">Income</h2>
              <div className="grid sm:grid-cols-2 gap-4">
                <div>
                  <label className="label">Monthly Income (₹)</label>
                  <input
                    type="number"
                    min={0}
                    placeholder="0"
                    className="input-field"
                    value={form.monthly_income || ''}
                    onChange={(e) => update('monthly_income', e.target.value === '' ? 0 : Number(e.target.value))}
                  />
                </div>
                <div>
                  <label className="label">Additional Income (₹)</label>
                  <input
                    type="number"
                    min={0}
                    placeholder="0"
                    className="input-field"
                    value={form.additional_income || ''}
                    onChange={(e) => update('additional_income', e.target.value === '' ? 0 : Number(e.target.value))}
                  />
                </div>
              </div>
              <div>
                <label className="label">Income Stability</label>
                <div className="grid grid-cols-3 gap-2">
                  {(['stable', 'moderately_stable', 'unstable'] as const).map((opt) => (
                    <button
                      type="button"
                      key={opt}
                      onClick={() => update('income_stability', opt)}
                      className={`rounded-xl border px-3 py-2.5 text-sm font-medium capitalize transition-colors ${
                        form.income_stability === opt
                          ? 'border-brand-600 bg-brand-50 text-brand-700'
                          : 'border-slate-300 dark:border-ink-700 hover:bg-slate-50 dark:hover:bg-ink-700'
                      }`}
                    >
                      {opt.replace('_', ' ')}
                    </button>
                  ))}
                </div>
              </div>
            </>
          )}

          {step === 3 && (
            <>
              <h2 className="font-semibold text-lg">Expenses</h2>
              <div className="grid sm:grid-cols-2 gap-4">
                <div>
                  <label className="label">Monthly Essential Expenses (₹)</label>
                  <input
                    type="number"
                    min={0}
                    placeholder="0"
                    className="input-field"
                    value={form.essential_expenses || ''}
                    onChange={(e) => update('essential_expenses', e.target.value === '' ? 0 : Number(e.target.value))}
                  />
                  <p className="text-xs text-slate-500 mt-1">Rent, groceries, utilities, EMIs excluded here.</p>
                </div>
                <div>
                  <label className="label">Monthly Lifestyle Expenses (₹)</label>
                  <input
                    type="number"
                    min={0}
                    placeholder="0"
                    className="input-field"
                    value={form.lifestyle_expenses || ''}
                    onChange={(e) => update('lifestyle_expenses', e.target.value === '' ? 0 : Number(e.target.value))}
                  />
                  <p className="text-xs text-slate-500 mt-1">Dining out, entertainment, shopping, travel.</p>
                </div>
              </div>
              <div className="rounded-xl bg-slate-50 dark:bg-ink-700 px-4 py-3 text-sm">
                Total monthly expenditure: <span className="font-semibold">₹{(form.essential_expenses + form.lifestyle_expenses).toLocaleString('en-IN')}</span>
              </div>
            </>
          )}

          {step === 4 && (
            <>
              <h2 className="font-semibold text-lg">Savings and Investments</h2>
              <div>
                <label className="label">Emergency Fund (₹)</label>
                <input
                  type="number"
                  min={0}
                  placeholder="0"
                  className="input-field"
                  value={form.current_emergency_fund || ''}
                  onChange={(e) => update('current_emergency_fund', e.target.value === '' ? 0 : Number(e.target.value))}
                />
              </div>
              <div className="grid sm:grid-cols-2 gap-4">
                {investmentCategories.map((cat) => {
                  const inv = form.investments.find((i) => i.category === cat.key)
                  return (
                    <div key={cat.key}>
                      <label className="label">{cat.label} (₹)</label>
                      <input
                        type="number"
                        min={0}
                        placeholder="0"
                        className="input-field"
                        value={inv?.amount || ''}
                        onChange={(e) => updateInvestment(cat.key, e.target.value === '' ? 0 : Number(e.target.value))}
                      />
                    </div>
                  )
                })}
              </div>
            </>
          )}

          {step === 5 && (
            <>
              <h2 className="font-semibold text-lg">Debt</h2>
              {debtTypes.map((dt) => {
                const debt = form.debts.find((d) => d.debt_type === dt.key)
                return (
                  <div key={dt.key} className="border border-slate-200 dark:border-ink-700 rounded-xl p-4">
                    <p className="font-medium text-sm mb-3">{dt.label}</p>
                    <div className="grid sm:grid-cols-3 gap-3">
                      <div>
                        <label className="label">Monthly EMI (₹)</label>
                        <input
                          type="number"
                          min={0}
                          placeholder="0"
                          className="input-field"
                          value={debt?.emi_amount || ''}
                          onChange={(e) => updateDebt(dt.key, { emi_amount: e.target.value === '' ? 0 : Number(e.target.value) })}
                        />
                      </div>
                      <div>
                        <label className="label">Outstanding (₹)</label>
                        <input
                          type="number"
                          min={0}
                          placeholder="0"
                          className="input-field"
                          value={debt?.outstanding_amount || ''}
                          onChange={(e) => updateDebt(dt.key, { outstanding_amount: e.target.value === '' ? 0 : Number(e.target.value) })}
                        />
                      </div>
                      <div>
                        <label className="label">Interest Rate (%)</label>
                        <input
                          type="number"
                          min={0}
                          max={100}
                          step="0.1"
                          placeholder="0"
                          className="input-field"
                          value={debt?.interest_rate || ''}
                          onChange={(e) => updateDebt(dt.key, { interest_rate: e.target.value === '' ? 0 : Number(e.target.value) })}
                        />
                      </div>
                    </div>
                  </div>
                )
              })}
            </>
          )}

          {step === 6 && (
            <>
              <h2 className="font-semibold text-lg">Risk Profile</h2>
              <div>
                <label className="label">Overall Risk Tolerance</label>
                <div className="grid grid-cols-3 gap-2">
                  {(['conservative', 'moderate', 'aggressive'] as const).map((opt) => (
                    <button
                      type="button"
                      key={opt}
                      onClick={() => update('risk_tolerance', opt)}
                      className={`rounded-xl border px-3 py-2.5 text-sm font-medium capitalize transition-colors ${
                        form.risk_tolerance === opt
                          ? 'border-brand-600 bg-brand-50 text-brand-700'
                          : 'border-slate-300 dark:border-ink-700 hover:bg-slate-50 dark:hover:bg-ink-700'
                      }`}
                    >
                      {opt}
                    </button>
                  ))}
                </div>
              </div>

              <div>
                <label className="label">How comfortable are you with market drops? (1 = very uncomfortable, 5 = very comfortable)</label>
                <input type="range" min={1} max={5} className="w-full" value={form.risk_questionnaire?.comfort_with_market_drops ?? 3}
                  onChange={(e) => updateQuestionnaire({ comfort_with_market_drops: Number(e.target.value) })} />
              </div>

              <div>
                <label className="label">If your investments dropped 10% in a month, you would…</label>
                <select className="input-field" value={form.risk_questionnaire?.reaction_to_10pct_loss ?? 'hold'}
                  onChange={(e) => updateQuestionnaire({ reaction_to_10pct_loss: e.target.value as any })}>
                  <option value="sell">Sell to avoid further losses</option>
                  <option value="hold">Hold and wait it out</option>
                  <option value="buy_more">Buy more while prices are lower</option>
                </select>
              </div>

              <div>
                <label className="label">Prior investment experience</label>
                <select className="input-field" value={form.risk_questionnaire?.prior_investment_experience ?? 'some'}
                  onChange={(e) => updateQuestionnaire({ prior_investment_experience: e.target.value as any })}>
                  <option value="none">None</option>
                  <option value="some">Some</option>
                  <option value="experienced">Experienced</option>
                </select>
              </div>
            </>
          )}

          {step === 7 && (
            <>
              <h2 className="font-semibold text-lg">Review & Confirm</h2>
              <p className="text-sm text-slate-500">
                Review your details below. You'll be able to add specific financial goals after this step,
                on the Goals page.
              </p>
              <div className="rounded-xl bg-slate-50 dark:bg-ink-700 p-4 text-sm space-y-1.5">
                <p>Age {form.current_age} → retiring at {form.retirement_age}</p>
                <p>Monthly income: ₹{(form.monthly_income + form.additional_income).toLocaleString('en-IN')}</p>
                <p>Monthly expenses: ₹{(form.essential_expenses + form.lifestyle_expenses).toLocaleString('en-IN')}</p>
                <p>Emergency fund: ₹{form.current_emergency_fund.toLocaleString('en-IN')}</p>
                <p>Total EMIs: ₹{form.debts.reduce((s, d) => s + d.emi_amount, 0).toLocaleString('en-IN')}</p>
                <p>Risk tolerance: <span className="capitalize">{form.risk_tolerance}</span></p>
              </div>
            </>
          )}
        </div>

        <div className="flex items-center justify-between mt-6">
          <button onClick={back} disabled={step === 1} className="btn-secondary disabled:opacity-40">Back</button>
          {step < TOTAL_STEPS ? (
            <button onClick={next} className="btn-primary">Continue</button>
          ) : (
            <button onClick={handleSubmit} disabled={saving} className="btn-primary">
              {saving ? 'Saving…' : 'Save Profile'}
            </button>
          )}
        </div>
      </div>
    </AppLayout>
  )
}

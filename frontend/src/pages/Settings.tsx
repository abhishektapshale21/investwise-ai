import React, { useState } from 'react'
import AppLayout from '../components/AppLayout'
import { useAuth } from '../hooks/useAuth'
import { planApi } from '../services/api'

export default function Settings() {
  const { user } = useAuth()
  const [inflation, setInflation] = useState('6')
  const [swr, setSwr] = useState('4')
  const [expectedReturn, setExpectedReturn] = useState('')
  const [saving, setSaving] = useState(false)
  const [message, setMessage] = useState('')

  const applyAssumptions = async () => {
    setSaving(true)
    setMessage('')
    try {
      await planApi.generate({
        inflation_rate: Number(inflation) / 100,
        safe_withdrawal_rate: Number(swr) / 100,
        expected_annual_return: expectedReturn ? Number(expectedReturn) / 100 : null,
      })
      setMessage('Your plan was regenerated with the new assumptions. Visit the Dashboard to view it.')
    } catch (err: any) {
      setMessage(err?.response?.data?.detail || 'Could not regenerate your plan.')
    } finally {
      setSaving(false)
    }
  }

  return (
    <AppLayout>
      <h1 className="text-2xl font-bold mb-6">Settings</h1>

      <div className="grid lg:grid-cols-2 gap-6">
        <div className="card">
          <h2 className="font-semibold mb-4">Account</h2>
          <div className="space-y-3 text-sm">
            <div>
              <p className="text-slate-500">Name</p>
              <p className="font-medium">{user?.name}</p>
            </div>
            <div>
              <p className="text-slate-500">Email</p>
              <p className="font-medium">{user?.email}</p>
            </div>
          </div>
        </div>

        <div className="card">
          <h2 className="font-semibold mb-1">Planning Assumptions</h2>
          <p className="text-xs text-slate-500 mb-4">
            These configurable assumptions feed directly into your financial engine calculations. Adjust them to
            see a more conservative or optimistic plan.
          </p>
          <div className="space-y-4">
            <div>
              <label className="label">Inflation Rate (%)</label>
              <input type="number" step="0.1" className="input-field" value={inflation} onChange={(e) => setInflation(e.target.value)} />
            </div>
            <div>
              <label className="label">Safe Withdrawal Rate (%)</label>
              <input type="number" step="0.1" className="input-field" value={swr} onChange={(e) => setSwr(e.target.value)} />
              <p className="text-xs text-slate-500 mt-1">Used to estimate your retirement corpus target. 4% is a common default.</p>
            </div>
            <div>
              <label className="label">Expected Annual Return (%) — optional override</label>
              <input type="number" step="0.1" className="input-field" placeholder="Use risk-tolerance default" value={expectedReturn} onChange={(e) => setExpectedReturn(e.target.value)} />
            </div>
            <button onClick={applyAssumptions} disabled={saving} className="btn-primary w-full">
              {saving ? 'Regenerating…' : 'Apply & Regenerate Plan'}
            </button>
            {message && <p className="text-sm text-slate-600 dark:text-slate-300">{message}</p>}
          </div>
        </div>
      </div>

      <div className="card mt-6">
        <h2 className="font-semibold mb-2">Disclaimer</h2>
        <p className="text-sm text-slate-500">
          InvestWise AI provides educational financial planning tools only. It is not personalized advice from a
          licensed financial advisor, does not guarantee any investment returns, and all expected-return and
          inflation figures are configurable assumptions, not promises. Please consult a certified financial
          advisor before making significant financial decisions.
        </p>
      </div>
    </AppLayout>
  )
}

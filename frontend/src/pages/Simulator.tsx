import React, { useState } from 'react'
import AppLayout from '../components/AppLayout'
import { simulatorApi } from '../services/api'
import type { SimulatorResult } from '../types'

const fmt = (n: number) => `₹${Math.round(n).toLocaleString('en-IN')}`

export default function Simulator() {
  const [monthlyIncome, setMonthlyIncome] = useState<string>('')
  const [monthlyInvestment, setMonthlyInvestment] = useState<string>('')
  const [retirementAge, setRetirementAge] = useState<string>('')
  const [expectedReturn, setExpectedReturn] = useState<string>('10')
  const [inflationRate, setInflationRate] = useState<string>('6')
  const [result, setResult] = useState<SimulatorResult | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const runSimulation = async () => {
    setLoading(true)
    setError('')
    try {
      const payload: Record<string, number> = {}
      if (monthlyIncome) payload.monthly_income = Number(monthlyIncome)
      if (monthlyInvestment) payload.monthly_investment_override = Number(monthlyInvestment)
      if (retirementAge) payload.retirement_age = Number(retirementAge)
      if (expectedReturn) payload.expected_return = Number(expectedReturn) / 100
      if (inflationRate) payload.inflation_rate = Number(inflationRate) / 100

      const data = await simulatorApi.calculate(payload)
      setResult(data)
    } catch (err: any) {
      setError(err?.response?.data?.detail || 'Could not run the simulation. Please complete your financial profile first.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <AppLayout>
      <h1 className="text-2xl font-bold mb-1">What-If Simulator</h1>
      <p className="text-slate-500 mb-6">Adjust the assumptions below to see how they'd affect your retirement plan. Leave a field blank to use your current profile value.</p>

      <div className="grid lg:grid-cols-2 gap-6">
        <div className="card space-y-4">
          <h2 className="font-semibold">Adjust Your Scenario</h2>
          <div>
            <label className="label">Monthly Income (₹)</label>
            <input type="number" className="input-field" placeholder="Use current value" value={monthlyIncome} onChange={(e) => setMonthlyIncome(e.target.value)} />
          </div>
          <div>
            <label className="label">Monthly Investment (₹)</label>
            <input type="number" className="input-field" placeholder="e.g. add ₹5,000 more per month" value={monthlyInvestment} onChange={(e) => setMonthlyInvestment(e.target.value)} />
          </div>
          <div>
            <label className="label">Retirement Age</label>
            <input type="number" className="input-field" placeholder="Use current value" value={retirementAge} onChange={(e) => setRetirementAge(e.target.value)} />
          </div>
          <div>
            <label className="label">Expected Annual Return (%)</label>
            <input type="number" className="input-field" value={expectedReturn} onChange={(e) => setExpectedReturn(e.target.value)} />
          </div>
          <div>
            <label className="label">Inflation Rate (%)</label>
            <input type="number" className="input-field" value={inflationRate} onChange={(e) => setInflationRate(e.target.value)} />
          </div>
          <button onClick={runSimulation} disabled={loading} className="btn-primary w-full">
            {loading ? 'Simulating…' : 'Run Simulation'}
          </button>
          {error && <p className="text-sm text-red-600">{error}</p>}
        </div>

        <div className="space-y-6">
          {result ? (
            <>
              <div className="card">
                <h2 className="font-semibold mb-4">Current vs. Scenario</h2>
                <div className="grid grid-cols-2 gap-4 text-sm">
                  <div>
                    <p className="text-slate-500 text-xs uppercase mb-2">Current Trajectory</p>
                    <p className="mb-1">Projected corpus: <span className="font-semibold">{fmt(result.baseline.current_projected_corpus)}</span></p>
                    <p className="mb-1">Gap: <span className="font-semibold">{fmt(result.baseline.retirement_gap)}</span></p>
                    <p>Readiness: <span className="font-semibold">{result.baseline.retirement_readiness_percentage}%</span></p>
                  </div>
                  <div>
                    <p className="text-brand-600 text-xs uppercase mb-2">New Scenario</p>
                    <p className="mb-1">Projected corpus: <span className="font-semibold">{fmt(result.scenario.current_projected_corpus)}</span></p>
                    <p className="mb-1">Gap: <span className="font-semibold">{fmt(result.scenario.retirement_gap)}</span></p>
                    <p>Readiness: <span className="font-semibold">{result.scenario.retirement_readiness_percentage}%</span></p>
                  </div>
                </div>
              </div>

              <div className="card text-center">
                <p className="text-sm text-slate-500 mb-1">Additional Projected Wealth</p>
                <p className={`text-3xl font-bold ${result.additional_projected_wealth >= 0 ? 'text-emerald-600' : 'text-red-600'}`}>
                  {result.additional_projected_wealth >= 0 ? '+' : ''}{fmt(result.additional_projected_wealth)}
                </p>
                <p className="text-xs text-slate-500 mt-2">
                  Compared to your current trajectory, by retirement at age {result.inputs_used.retirement_age}.
                </p>
              </div>

              <div className="card text-xs text-slate-500 space-y-1">
                <p>Assumptions used: {(result.inputs_used.expected_annual_return * 100).toFixed(1)}% expected return, {(result.inputs_used.inflation_rate * 100).toFixed(1)}% inflation.</p>
                <p>Monthly investment modeled: {fmt(result.inputs_used.monthly_investment)}</p>
              </div>
            </>
          ) : (
            <div className="card text-center py-16 text-slate-500">
              Adjust the inputs and run a simulation to see the results here.
            </div>
          )}
        </div>
      </div>
    </AppLayout>
  )
}

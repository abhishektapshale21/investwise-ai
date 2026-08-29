import React from 'react'
import { Link } from 'react-router-dom'

const features = [
  {
    icon: '🧮',
    title: 'Deterministic Financial Engine',
    desc: 'Every number — surplus, SIPs, retirement corpus — comes from transparent formulas, not guesswork.',
  },
  {
    icon: '🎯',
    title: 'Goal-Based Planning',
    desc: 'Track retirement, a house, education, and more, each with its own inflation-adjusted target and SIP.',
  },
  {
    icon: '📊',
    title: 'Smart Asset Allocation',
    desc: 'Equity / debt / gold / cash splits that adapt to your risk profile, age, debt, and emergency fund status.',
  },
  {
    icon: '🤖',
    title: 'AI-Powered Explanations',
    desc: 'A plain-language walkthrough of your plan — the AI explains the numbers, it never invents them.',
  },
  {
    icon: '🧪',
    title: 'What-If Simulator',
    desc: 'See instantly how investing more, retiring later, or changing assumptions affects your future.',
  },
  {
    icon: '🛡️',
    title: 'Health & Readiness Scores',
    desc: 'A 0–100 financial health score and retirement readiness percentage you can track over time.',
  },
]

const steps = [
  { step: '1', title: 'Share your financial details', desc: 'Income, expenses, savings, debts, and goals — via a guided multi-step form.' },
  { step: '2', title: 'Get a deterministic plan', desc: 'Our financial engine calculates your surplus, emergency fund gap, retirement corpus, and more.' },
  { step: '3', title: 'Understand & simulate', desc: 'Read an AI-generated explanation and try "what-if" scenarios to see how choices affect your future.' },
]

export default function Landing() {
  return (
    <div className="min-h-screen bg-white dark:bg-ink-900">
      {/* Nav */}
      <header className="border-b border-slate-200 dark:border-ink-700">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="h-8 w-8 rounded-lg bg-brand-600 flex items-center justify-center text-white font-bold">IW</div>
            <span className="font-bold text-lg">InvestWise AI</span>
          </div>
          <div className="flex items-center gap-3">
            <Link to="/login" className="btn-secondary text-sm">Log in</Link>
            <Link to="/signup" className="btn-primary text-sm">Get Started</Link>
          </div>
        </div>
      </header>

      {/* Hero */}
      <section className="max-w-5xl mx-auto px-6 pt-20 pb-16 text-center">
        <span className="inline-block badge bg-brand-50 text-brand-700 mb-5">Educational financial planning, not licensed advice</span>
        <h1 className="text-4xl md:text-6xl font-extrabold tracking-tight text-slate-900 dark:text-white">
          Plan Your <span className="text-brand-600">Financial Future</span>
        </h1>
        <p className="mt-5 text-lg text-slate-600 dark:text-slate-300 max-w-2xl mx-auto">
          InvestWise AI turns your income, expenses, debts, and goals into a personalized, transparent
          investment and retirement plan — powered by real financial formulas, explained in plain English.
        </p>
        <div className="mt-8 flex items-center justify-center gap-4">
          <Link to="/signup" className="btn-primary text-base px-7 py-3">Get Your Financial Plan</Link>
          <Link to="/login" className="btn-secondary text-base px-7 py-3">I already have an account</Link>
        </div>
      </section>

      {/* How it works */}
      <section className="bg-slate-50 dark:bg-ink-800 py-16">
        <div className="max-w-6xl mx-auto px-6">
          <h2 className="text-2xl md:text-3xl font-bold text-center mb-10">How It Works</h2>
          <div className="grid md:grid-cols-3 gap-6">
            {steps.map((s) => (
              <div key={s.step} className="card text-center">
                <div className="h-10 w-10 mx-auto rounded-full bg-brand-600 text-white flex items-center justify-center font-bold mb-4">
                  {s.step}
                </div>
                <h3 className="font-semibold text-lg mb-2">{s.title}</h3>
                <p className="text-sm text-slate-600 dark:text-slate-300">{s.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="max-w-6xl mx-auto px-6 py-16">
        <h2 className="text-2xl md:text-3xl font-bold text-center mb-10">Everything You Need to Plan With Confidence</h2>
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {features.map((f) => (
            <div key={f.title} className="card">
              <div className="text-3xl mb-3">{f.icon}</div>
              <h3 className="font-semibold text-lg mb-2">{f.title}</h3>
              <p className="text-sm text-slate-600 dark:text-slate-300">{f.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* CTA */}
      <section className="bg-brand-600 py-16">
        <div className="max-w-3xl mx-auto px-6 text-center">
          <h2 className="text-3xl font-bold text-white mb-4">Ready to see where you stand?</h2>
          <p className="text-brand-50 mb-8">
            Set up your financial profile in a few minutes and get a complete, personalized plan.
          </p>
          <Link to="/signup" className="inline-flex items-center justify-center rounded-xl bg-white text-brand-700 font-semibold px-7 py-3 hover:bg-brand-50 transition-colors">
            Get Your Financial Plan
          </Link>
        </div>
      </section>

      <footer className="max-w-7xl mx-auto px-6 py-8 text-center text-xs text-slate-500">
        InvestWise AI provides educational financial planning tools only. It does not constitute personalized
        financial advice from a licensed advisor. Expected returns are assumptions, not guarantees.
      </footer>
    </div>
  )
}

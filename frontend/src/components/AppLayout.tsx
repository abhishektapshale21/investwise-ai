import React, { useState } from 'react'
import { NavLink } from 'react-router-dom'
import Sidebar from './Sidebar'

const navItems = [
  { to: '/dashboard', label: 'Dashboard', icon: '📊' },
  { to: '/stock-analyzer', label: 'Stock Analyzer', icon: '📈' },
  { to: '/mutual-fund-analyzer', label: 'Mutual Funds', icon: '📑' },
  { to: '/market-intelligence', label: 'Market Intelligence', icon: '🌐' },
  { to: '/market-news', label: 'Market News & Sentiment', icon: '📰' },
  { to: '/model-performance', label: 'Model Accuracy', icon: '🎯' },
  { to: '/profile', label: 'Financial Profile', icon: '🧾' },
  { to: '/goals', label: 'Goals', icon: '🎯' },
  { to: '/investment-plan', label: 'Investment Plan', icon: '💼' },
  { to: '/simulator', label: 'What-If Simulator', icon: '🧮' },
  { to: '/ai-advisor', label: 'InvestWise AI Advisor', icon: '🤖' },
  { to: '/settings', label: 'Settings', icon: '⚙️' },
]

export default function AppLayout({ children }: { children: React.ReactNode }) {
  const [menuOpen, setMenuOpen] = useState(false)

  return (
    <div className="flex min-h-screen bg-slate-50 dark:bg-ink-900">
      <Sidebar />
      <div className="flex-1 min-w-0">
        <div className="md:hidden sticky top-0 z-10 bg-white dark:bg-ink-800 border-b border-slate-200 dark:border-ink-700 px-4 py-3 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="h-7 w-7 rounded-lg bg-brand-600 flex items-center justify-center text-white font-bold text-sm">IW</div>
            <span className="font-bold">InvestWise AI</span>
          </div>
          <button onClick={() => setMenuOpen((o) => !o)} className="text-2xl leading-none">
            ☰
          </button>
        </div>
        {menuOpen && (
          <div className="md:hidden bg-white dark:bg-ink-800 border-b border-slate-200 dark:border-ink-700 px-4 py-2 space-y-1">
            {navItems.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                onClick={() => setMenuOpen(false)}
                className={({ isActive }) =>
                  `flex items-center gap-2.5 rounded-lg px-3 py-2 text-sm font-medium ${
                    isActive ? 'bg-brand-50 text-brand-700' : 'text-slate-600 hover:bg-slate-100'
                  }`
                }
              >
                <span>{item.icon}</span>
                {item.label}
              </NavLink>
            ))}
          </div>
        )}
        <main className="max-w-7xl mx-auto px-4 md:px-8 py-6 md:py-8">{children}</main>
      </div>
    </div>
  )
}

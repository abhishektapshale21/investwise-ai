import React from 'react'
import { NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'

const navItems = [
  { to: '/dashboard', label: 'Dashboard', icon: '📊' },
  { to: '/stock-analyzer', label: 'Stock Analyzer', icon: '📈' },
  { to: '/mutual-fund-analyzer', label: 'Mutual Funds', icon: '📑' },
  { to: '/market-intelligence', label: 'Market Intelligence', icon: '🌐' },
  { to: '/market-news', label: 'Market News', icon: '📰' },
  { to: '/model-performance', label: 'Model Accuracy', icon: '🎯' },
  { to: '/profile', label: 'Financial Profile', icon: '🧾' },
  { to: '/goals', label: 'Goals', icon: '🎯' },
  { to: '/investment-plan', label: 'Investment Plan', icon: '💼' },
  { to: '/simulator', label: 'What-If Simulator', icon: '🧮' },
  { to: '/ai-advisor', label: 'InvestWise AI Advisor', icon: '🤖' },
  { to: '/settings', label: 'Settings', icon: '⚙️' },
]

export default function Sidebar() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  return (
    <aside className="hidden md:flex md:flex-col w-64 shrink-0 border-r border-slate-200 dark:border-ink-700 bg-white dark:bg-ink-800 h-screen sticky top-0">
      <div className="px-5 py-5 flex items-center gap-2 border-b border-slate-200 dark:border-ink-700">
        <div className="h-8 w-8 rounded-lg bg-brand-600 flex items-center justify-center text-white font-bold">IW</div>
        <span className="font-bold text-lg">InvestWise AI</span>
      </div>

      <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
        {navItems.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            className={({ isActive }) =>
              `flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-colors ${
                isActive
                  ? 'bg-brand-50 dark:bg-brand-950 text-brand-700 dark:text-brand-300'
                  : 'text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-ink-700'
              }`
            }
          >
            <span>{item.icon}</span>
            {item.label}
          </NavLink>
        ))}
      </nav>

      <div className="px-4 py-4 border-t border-slate-200 dark:border-ink-700">
        <div className="flex items-center gap-3 mb-3">
          <div className="h-9 w-9 rounded-full bg-brand-100 text-brand-700 flex items-center justify-center font-semibold">
            {user?.name?.charAt(0).toUpperCase()}
          </div>
          <div className="min-w-0">
            <p className="text-sm font-medium truncate">{user?.name}</p>
            <p className="text-xs text-slate-500 truncate">{user?.email}</p>
          </div>
        </div>
        <button
          onClick={() => {
            logout()
            navigate('/login')
          }}
          className="btn-secondary w-full text-sm"
        >
          Log out
        </button>
      </div>
    </aside>
  )
}

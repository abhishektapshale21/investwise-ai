import React from 'react'

export default function StatCard({
  label, value, subtext, tone = 'default',
}: {
  label: string
  value: string
  subtext?: string
  tone?: 'default' | 'positive' | 'negative' | 'warning'
}) {
  const toneClasses: Record<string, string> = {
    default: 'text-slate-900 dark:text-white',
    positive: 'text-emerald-600',
    negative: 'text-red-600',
    warning: 'text-amber-600',
  }

  return (
    <div className="card">
      <p className="text-xs font-medium text-slate-500 uppercase tracking-wide">{label}</p>
      <p className={`mt-2 text-2xl font-bold ${toneClasses[tone]}`}>{value}</p>
      {subtext && <p className="mt-1 text-xs text-slate-500">{subtext}</p>}
    </div>
  )
}

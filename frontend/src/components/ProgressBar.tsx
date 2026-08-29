import React from 'react'

export default function ProgressBar({ percentage, colorClass = 'bg-brand-600' }: { percentage: number; colorClass?: string }) {
  const clamped = Math.max(0, Math.min(100, percentage))
  return (
    <div className="w-full h-2.5 rounded-full bg-slate-100 dark:bg-ink-700 overflow-hidden">
      <div className={`h-full rounded-full ${colorClass} transition-all duration-500`} style={{ width: `${clamped}%` }} />
    </div>
  )
}

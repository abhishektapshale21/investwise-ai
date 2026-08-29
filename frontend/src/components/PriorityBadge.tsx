import React from 'react'

const styles: Record<string, string> = {
  Critical: 'bg-red-100 text-red-700',
  High: 'bg-orange-100 text-orange-700',
  Medium: 'bg-amber-100 text-amber-700',
  Low: 'bg-slate-100 text-slate-600',
}

export default function PriorityBadge({ priority }: { priority: string }) {
  return <span className={`badge ${styles[priority] ?? styles.Low}`}>{priority}</span>
}

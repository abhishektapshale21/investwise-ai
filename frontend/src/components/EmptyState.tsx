import React from 'react'
import { Link } from 'react-router-dom'

export default function EmptyState({
  icon = '📋', title, description, actionLabel, actionTo, onActionClick,
}: {
  icon?: string
  title: string
  description: string
  actionLabel?: string
  actionTo?: string
  onActionClick?: () => void
}) {
  return (
    <div className="card text-center py-14">
      <div className="text-4xl mb-3">{icon}</div>
      <h3 className="font-semibold text-lg mb-1.5">{title}</h3>
      <p className="text-sm text-slate-500 max-w-md mx-auto mb-5">{description}</p>
      {actionLabel && (
        onActionClick ? (
          <button type="button" onClick={onActionClick} className="btn-primary inline-flex">{actionLabel}</button>
        ) : actionTo ? (
          <Link to={actionTo} className="btn-primary inline-flex">{actionLabel}</Link>
        ) : null
      )}
    </div>
  )
}

/**
 * Recommendations — Staggered actionable advice cards with urgency indicators.
 */
export default function Recommendations({ items }) {
  if (!items || items.length === 0) return null

  const urgencyClass = {
    CRITICAL: 'urgency-critical',
    HIGH: 'urgency-high',
    MEDIUM: 'urgency-medium',
    LOW: 'urgency-low',
  }

  const urgencyBadgeClass = {
    CRITICAL: 'badge-critical',
    HIGH: 'badge-high',
    MEDIUM: 'badge-medium',
    LOW: 'badge-healthy',
  }

  return (
    <div className="card">
      <div className="card-title">
        <span className="icon">💡</span>
        Recommendations
      </div>

      <div className="recommendation-list">
        {items.map((rec, i) => (
          <div key={i} className={`recommendation-item ${urgencyClass[rec.urgency] || ''}`}>
            <span className="rec-icon">{rec.icon}</span>
            <div style={{ flex: 1 }}>
              <div className="rec-action">{rec.action}</div>
              <div className="rec-detail">{rec.detail}</div>
            </div>
            <span className={`badge ${urgencyBadgeClass[rec.urgency] || 'badge-healthy'} rec-badge`} style={{ fontSize: '0.6rem' }}>
              {rec.urgency}
            </span>
          </div>
        ))}
      </div>
    </div>
  )
}

/**
 * Alert Box — Conditional alert for high severity + high risk situations.
 */
export default function AlertBox({ type = 'critical', message }) {
  const alertClass = type === 'critical' ? 'alert-critical' : 'alert-warning'
  const icon = type === 'critical' ? '🚨' : '⚠️'

  return (
    <div className={`alert-box ${alertClass}`}>
      <span className="alert-icon">{icon}</span>
      <div style={{ fontWeight: 600 }}>{message}</div>
    </div>
  )
}

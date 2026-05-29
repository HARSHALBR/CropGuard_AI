/**
 * Confidence Breakdown — Horizontal bar chart showing AI confidence for each disease class.
 * Visualizes the full probability distribution from the 6-class model.
 */
export default function ConfidenceBreakdown({ detection }) {
  const probs = detection?.class_probabilities
  if (!probs || Object.keys(probs).length === 0) return null

  // Sort by probability descending
  const sorted = Object.entries(probs).sort((a, b) => b[1] - a[1])
  const maxProb = sorted[0]?.[1] || 1

  const classColors = {
    'Healthy': 'var(--color-healthy)',
    'Leaf Blight': '#D4780A',
    'Rust': '#E8890C',
    'Leaf Spot': '#8B5E3C',
    'Powdery Mildew': '#7C8DA0',
    'Pest Damage': '#C1121F',
  }

  const classIcons = {
    'Healthy': '🌿',
    'Leaf Blight': '🍂',
    'Rust': '🟠',
    'Leaf Spot': '🟤',
    'Powdery Mildew': '🌫️',
    'Pest Damage': '🐛',
  }

  return (
    <div className="card">
      <div className="card-title">
        <span className="icon">🧠</span>
        AI Confidence Breakdown
      </div>
      <div className="confidence-subtitle">
        Model prediction probabilities for each class
      </div>

      <div className="prob-chart">
        {sorted.map(([cls, prob], i) => {
          const pct = (prob * 100)
          const barWidth = maxProb > 0 ? (prob / maxProb) * 100 : 0
          const isTop = i === 0

          return (
            <div key={cls} className={`prob-row ${isTop ? 'prob-row-top' : ''}`}>
              <div className="prob-meta">
                <span className="prob-icon">{classIcons[cls] || '❓'}</span>
                <span className="prob-label">{cls}</span>
              </div>
              <div className="prob-bar-track">
                <div
                  className="prob-bar-fill"
                  style={{
                    width: `${barWidth}%`,
                    background: classColors[cls] || 'var(--color-primary)',
                    animationDelay: `${i * 120}ms`,
                  }}
                />
              </div>
              <span className={`prob-value ${isTop ? 'prob-value-top' : ''}`}>
                {pct.toFixed(1)}%
              </span>
            </div>
          )
        })}
      </div>
    </div>
  )
}

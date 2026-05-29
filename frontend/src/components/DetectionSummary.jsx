import { useState, useEffect, useRef } from 'react'
import { Radar, RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, ResponsiveContainer, Tooltip as RechartsTooltip } from 'recharts'

/**
 * Animated counter hook — smoothly counts from 0 to target value.
 */
function useAnimatedValue(target, duration = 900) {
  const [value, setValue] = useState(0)
  const rafRef = useRef(null)

  useEffect(() => {
    let start = null
    const from = 0

    const step = (timestamp) => {
      if (!start) start = timestamp
      const progress = Math.min((timestamp - start) / duration, 1)
      // easeOutCubic
      const eased = 1 - Math.pow(1 - progress, 3)
      setValue(from + (target - from) * eased)
      if (progress < 1) {
        rafRef.current = requestAnimationFrame(step)
      }
    }

    rafRef.current = requestAnimationFrame(step)
    return () => cancelAnimationFrame(rafRef.current)
  }, [target, duration])

  return value
}

/**
 * Vegetation Index Bar — Single index with animated fill and health interpretation.
 */
function VegIndexBar({ name, label, value, description, delay = 0 }) {
  // Map typical index ranges to 0-100%
  const ranges = {
    vndvi: { min: -0.3, max: 0.5, thresholds: [0, 0.15, 0.3] },
    gli: { min: -0.2, max: 0.4, thresholds: [-0.05, 0.1, 0.25] },
    mgrvi: { min: -0.3, max: 0.5, thresholds: [0, 0.15, 0.3] },
    vari: { min: -0.5, max: 0.8, thresholds: [0, 0.2, 0.4] },
    exg: { min: -0.3, max: 0.5, thresholds: [-0.05, 0.1, 0.25] },
    tgi: { min: -0.15, max: 0.25, thresholds: [-0.02, 0.05, 0.12] },
  }

  const range = ranges[name] || { min: -0.5, max: 0.5, thresholds: [0, 0.15, 0.3] }
  const normalized = Math.max(0, Math.min(100,
    ((value - range.min) / (range.max - range.min)) * 100
  ))

  const getHealthColor = () => {
    if (value <= range.thresholds[0]) return 'var(--color-high)'
    if (value <= range.thresholds[1]) return 'var(--color-medium)'
    if (value <= range.thresholds[2]) return 'var(--color-low)'
    return 'var(--color-healthy)'
  }

  const getHealthLabel = () => {
    if (value <= range.thresholds[0]) return 'Severe Stress'
    if (value <= range.thresholds[1]) return 'Mild Stress'
    if (value <= range.thresholds[2]) return 'Moderate'
    return 'Healthy'
  }

  return (
    <div className="veg-index-item" style={{ animationDelay: `${delay}ms` }}>
      <div className="veg-index-header">
        <div className="veg-index-name">
          <span className="veg-index-abbr">
            {label} 
            <span className="help-icon print-hide" data-tooltip={description}>?</span>
          </span>
          <span className="veg-index-desc">{description}</span>
        </div>
        <div className="veg-index-values">
          <span className="veg-index-number" style={{ color: getHealthColor() }}>
            {value?.toFixed(3) || '0.000'}
          </span>
          <span className="veg-index-health" style={{ color: getHealthColor() }}>
            {getHealthLabel()}
          </span>
        </div>
      </div>
      <div className="veg-index-bar-track">
        <div
          className="veg-index-bar-fill"
          style={{
            width: `${normalized}%`,
            background: `linear-gradient(90deg, var(--color-high), var(--color-medium), var(--color-low), var(--color-healthy))`,
            backgroundSize: '400% 100%',
            backgroundPosition: `${100 - normalized}% 0%`,
            animationDelay: `${delay + 200}ms`,
          }}
        />
      </div>
    </div>
  )
}

/**
 * Multi-Index Vegetation Panel — Shows all 6 vegetation indices.
 */
function VegetationIndicesPanel({ indices, legacyValue }) {
  if (!indices || Object.keys(indices).length === 0) {
    // Fallback to legacy single value
    return <LegacyNDVIGauge value={legacyValue} />
  }

  const indexConfig = [
    { name: 'vndvi', label: 'vNDVI', description: 'Visible NDVI', help: 'Measures overall plant health and greenness. Low values indicate severe stress or dead tissue.' },
    { name: 'gli', label: 'GLI', description: 'Green Leaf Index', help: 'Identifies green leaves against soil and water. Highly sensitive to chlorosis (yellowing).' },
    { name: 'mgrvi', label: 'MGRVI', description: 'Modified Green-Red', help: 'Compares green vs red reflectance. Best for detecting very early-stage vegetation stress.' },
    { name: 'vari', label: 'VARI', description: 'Atm. Resistant', help: 'Minimizes atmospheric effects. Useful for tracking crop health over long periods.' },
    { name: 'exg', label: 'ExG', description: 'Excess Green', help: 'Distinguishes plant canopy from soil background. Drops sharply when necrotic (brown) spots form.' },
    { name: 'tgi', label: 'TGI', description: 'Triangular Green', help: 'Correlates directly with leaf chlorophyll content. Very sensitive to nutrient deficiencies.' },
  ]

  // Overall health score (average of normalized indices)
  const avgValue = Object.values(indices).reduce((a, b) => a + b, 0) / Object.values(indices).length
  const overallHealth = avgValue > 0.2 ? 'Healthy' : avgValue > 0.1 ? 'Moderate' : avgValue > 0 ? 'Mild Stress' : 'Severe Stress'
  const overallColor = avgValue > 0.2 ? 'var(--color-healthy)' : avgValue > 0.1 ? 'var(--color-low)' : avgValue > 0 ? 'var(--color-medium)' : 'var(--color-high)'

  return (
    <div className="metric-card veg-indices-card">
      <div className="veg-indices-header">
        <div className="veg-overall">
          <span className="veg-overall-icon">🌱</span>
          <div>
            <div className="metric-label">Vegetation Health Index</div>
            <div className="veg-overall-status" style={{ color: overallColor }}>
              {overallHealth}
            </div>
          </div>
        </div>
        <div className="veg-overall-score" style={{ color: overallColor }}>
          {avgValue.toFixed(3)}
        </div>
      </div>

      <div className="veg-indices-grid">
        {indexConfig.map((cfg, i) => (
          <VegIndexBar
            key={cfg.name}
            name={cfg.name}
            label={cfg.label}
            value={indices[cfg.name] || 0}
            description={cfg.help}
            delay={i * 80}
          />
        ))}
      </div>

      <div className="veg-indices-legend">
        <span><span className="legend-dot" style={{ background: 'var(--color-high)' }}></span> Stress</span>
        <span><span className="legend-dot" style={{ background: 'var(--color-medium)' }}></span> Mild</span>
        <span><span className="legend-dot" style={{ background: 'var(--color-low)' }}></span> Moderate</span>
        <span><span className="legend-dot" style={{ background: 'var(--color-healthy)' }}></span> Healthy</span>
      </div>
    </div>
  )
}

/**
 * Legacy vNDVI Gauge — fallback when no multi-index data available.
 */
function LegacyNDVIGauge({ value }) {
  const normalized = Math.max(0, Math.min(100, ((value + 0.2) / 0.8) * 100))
  const animatedPos = useAnimatedValue(normalized, 1200)

  const getLabel = () => {
    if (value > 0.3) return 'Healthy Canopy'
    if (value > 0.15) return 'Moderate Vigor'
    if (value > 0) return 'Mild Stress'
    return 'Severe Stress'
  }

  return (
    <div className="metric-card ndvi-card">
      <div className="metric-label">Vegetation Health (vNDVI)</div>
      <div className="ndvi-value-row">
        <span className="ndvi-number">{value?.toFixed(3) || '0.000'}</span>
        <span className="ndvi-label-text">{getLabel()}</span>
      </div>
      <div className="ndvi-gauge">
        <div className="ndvi-track">
          <div
            className="ndvi-marker"
            style={{ left: `${animatedPos}%` }}
          >
            <div className="ndvi-marker-dot" />
            <div className="ndvi-marker-line" />
          </div>
        </div>
        <div className="ndvi-scale">
          <span>Stress</span>
          <span>Moderate</span>
          <span>Healthy</span>
        </div>
      </div>
    </div>
  )
}

/**
 * Disease Radar Chart — Visualizes class probabilities.
 */
function DiseaseRadarChart({ probabilities }) {
  if (!probabilities || Object.keys(probabilities).length === 0) return null

  // Format data for Recharts
  const data = Object.entries(probabilities).map(([key, value]) => ({
    subject: key.replace(' ', '\n'), 
    A: Math.round(value * 100),
    fullMark: 100,
  }))

  return (
    <div className="metric-card radar-card animate-slide-up delay-200">
      <div className="metric-label">Disease Probability Spread</div>
      <div style={{ width: '100%', height: 260, marginTop: '10px' }}>
        <ResponsiveContainer width="100%" height="100%">
          <RadarChart cx="50%" cy="50%" outerRadius="70%" data={data}>
            <PolarGrid stroke="var(--border-subtle)" />
            <PolarAngleAxis 
              dataKey="subject" 
              tick={{ fill: 'var(--color-text-secondary)', fontSize: 11, fontWeight: 600 }} 
            />
            <PolarRadiusAxis 
              angle={30} 
              domain={[0, 100]} 
              tick={false} 
              axisLine={false} 
            />
            <RechartsTooltip 
              contentStyle={{ 
                backgroundColor: 'rgba(20,20,20,0.85)', 
                backdropFilter: 'blur(8px)',
                border: '1px solid #333',
                borderRadius: '8px',
                color: 'white'
              }}
              formatter={(value) => [`${value}%`, 'Probability']}
            />
            <Radar
              name="Probability"
              dataKey="A"
              stroke="#06d6a0"
              fill="#06d6a0"
              fillOpacity={0.4}
            />
          </RadarChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}

/**
 * Detection Summary — 4 metric cards with animated counters + Vegetation Indices panel.
 */
export default function DetectionSummary({ detection }) {
  if (!detection) return null

  const confidencePct = useAnimatedValue(detection.confidence * 100, 1000)
  const infectionPct = useAnimatedValue(detection.infection_ratio * 100, 1000)

  const severityClass = {
    Healthy: 'badge-healthy',
    Low: 'badge-low',
    Medium: 'badge-medium',
    High: 'badge-high',
  }[detection.severity] || 'badge-healthy'

  const statusColor = detection.label === 'Diseased' ? 'var(--color-high)' : 'var(--color-healthy)'

  return (
    <div className="detection-grid">
      {/* Status */}
      <div className="metric-card">
        <div className="metric-label">Status</div>
        <div className="metric-value" style={{ color: statusColor }}>
          {detection.label === 'Diseased' ? '🔴' : '🟢'} {detection.label}
        </div>
        {detection.disease_type && (
          <div className="metric-sub">{detection.disease_type}</div>
        )}
      </div>

      {/* Confidence — Animated */}
      <div className="metric-card">
        <div className="metric-label">Confidence</div>
        <div className="metric-value" style={{ color: 'var(--color-primary)' }}>
          {confidencePct.toFixed(1)}%
        </div>
        <div style={{ marginTop: 8 }}>
          <div className="progress-bar">
            <div
              className="progress-fill"
              style={{ width: `${confidencePct}%` }}
            />
          </div>
        </div>
      </div>

      {/* Severity */}
      <div className="metric-card">
        <div className="metric-label">Severity</div>
        <div style={{ marginTop: 4 }}>
          <span className={`badge ${severityClass} ${detection.severity === 'High' ? 'badge-glow' : ''}`}>
            {detection.severity}
          </span>
        </div>
        <div className="metric-sub">
          {detection.severity === 'Healthy' && 'No action needed'}
          {detection.severity === 'Low' && 'Monitor closely'}
          {detection.severity === 'Medium' && 'Inspect field'}
          {detection.severity === 'High' && 'Immediate action'}
        </div>
      </div>

      {/* Infected Area — Animated */}
      <div className="metric-card">
        <div className="metric-label">Infected Area</div>
        <div className="metric-value" style={{ color: statusColor }}>
          {infectionPct.toFixed(1)}%
        </div>
        <div className="metric-sub">
          {detection.infected_zones > 0
            ? `${detection.infected_zones} zone${detection.infected_zones > 1 ? 's' : ''} detected`
            : 'No infected zones'
          }
        </div>
      </div>

      {/* Vegetation Indices Panel — Full width */}
      <VegetationIndicesPanel
        indices={detection.vegetation_indices}
        legacyValue={detection.vegetation_index || 0}
      />

      {/* Probability Radar Chart if available */}
      {detection.class_probabilities && Object.keys(detection.class_probabilities).length > 0 && (
        <DiseaseRadarChart probabilities={detection.class_probabilities} />
      )}
    </div>
  )
}

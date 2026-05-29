import { useState } from 'react'
import ImagePanel from './ImagePanel.jsx'
import DetectionSummary from './DetectionSummary.jsx'
import WeatherPanel from './WeatherPanel.jsx'
import RiskForecast from './RiskForecast.jsx'
import AlertBox from './AlertBox.jsx'
import Recommendations from './Recommendations.jsx'
import ReportActions from './ReportActions.jsx'

/**
 * Dashboard — Unified results view with all analysis panels.
 */
export default function Dashboard({ data, onNewScan }) {
  if (!data) return null

  const result = data.results?.[0]
  const detection = result?.detection
  const weather = data.weather
  const risk = data.risk
  const recommendations = data.recommendations
  const report = data.report

  const showAlert = detection?.severity === 'High' && risk?.risk_level_current === 'High'
  const showWarning = (detection?.severity === 'High' || detection?.severity === 'Medium') &&
                      (risk?.risk_level_current === 'High' || risk?.risk_level_current === 'Medium')

  return (
    <div className="dashboard">
      <div className="container">
        {/* Dashboard Header */}
        <div className="dashboard-header">
          <h2>📊 Analysis Results</h2>
          <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
            <span className="print-hide" style={{ fontSize: 'var(--fs-xs)', color: 'var(--color-text-secondary)' }}>
              Scan ID: {data.scan_id?.slice(0, 8)} · {data.processing_time_ms}ms
            </span>
            <button className="btn btn-secondary btn-sm print-hide" onClick={() => window.print()}>
              📄 Export PDF
            </button>
            <button className="btn btn-secondary btn-sm print-hide" onClick={onNewScan}>
              🔄 New Scan
            </button>
          </div>
        </div>

        {/* Critical Action Banner */}
        {detection?.label === 'Diseased' && (
          <div className="action-required-banner animate-slide-up delay-100">
            <div className="action-icon">⚠️</div>
            <div className="action-content">
              <h4>Immediate Action Required: {detection.disease_type} Detected</h4>
              <p>The AI has assessed a {detection.severity.toLowerCase()} severity infection affecting ~{(detection.infection_ratio * 100).toFixed(1)}% of the scanned area. Please review the recommended actions below to prevent further crop loss over the next 48 hours.</p>
            </div>
          </div>
        )}

        {/* Image Comparison */}
        <div className="dashboard-section animate-slide-up delay-200">
          <ImagePanel result={result} />
        </div>

        {/* Detection Summary Metrics */}
        <div className="dashboard-section animate-slide-up delay-300">
          <DetectionSummary detection={detection} />
        </div>

        {/* Weather + Risk (side by side) */}
        <div className="dashboard-section grid-2 animate-slide-up delay-400">
          <WeatherPanel weather={weather} />
          <RiskForecast risk={risk} weather={weather} />
        </div>

        {/* Recommendations */}
        <div className="dashboard-section animate-slide-up delay-500">
          <Recommendations items={recommendations} />
        </div>

        {/* Report Actions */}
        <div className="print-hide">
          <ReportActions report={report} onNewScan={onNewScan} />
        </div>
      </div>
    </div>
  )
}

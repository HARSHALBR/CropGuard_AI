/**
 * Risk Forecast — Enhanced 5-day forecast timeline with per-day risk and instructions.
 * Shows risk gauge, trend, contributing factors, and a day-by-day action plan.
 */
export default function RiskForecast({ risk, weather }) {
  if (!risk) return null

  const riskColors = {
    Low: 'var(--color-healthy)',
    Medium: 'var(--color-medium)',
    High: 'var(--color-high)',
  }

  const trendIcons = {
    Increasing: '📈',
    Stable: '➡️',
    Decreasing: '📉',
  }

  const riskBadgeClass = {
    Low: 'badge-healthy',
    Medium: 'badge-medium',
    High: 'badge-high',
  }

  const weatherIcons = {
    'Clear': '☀️', 'Sunny': '☀️',
    'Partly Cloudy': '⛅', 'Cloudy': '☁️',
    'Rain': '🌧️', 'Rain Likely': '🌧️', 'Rain likely': '🌧️',
    'Thunderstorms': '⛈️', 'Light Rain': '🌦️',
    'Snow': '🌨️', 'Drizzle': '🌦️', 'Overcast': '☁️',
  }

  const getWeatherIcon = (desc) => {
    if (!desc) return '🌤️'
    for (const [key, icon] of Object.entries(weatherIcons)) {
      if (desc.toLowerCase().includes(key.toLowerCase())) return icon
    }
    return '🌤️'
  }

  const gaugePercent = Math.round(risk.risk_score * 100)
  const dailyForecast = risk.daily_forecast || []

  return (
    <div className="card risk-forecast-card">
      <div className="card-title">
        <span className="icon">📊</span>
        Risk Forecast
      </div>

      {/* Risk Gauge */}
      <div className="risk-gauge-container">
        <div className="risk-gauge">
          <div className="risk-gauge-bg" />
          <div className="risk-gauge-needle" style={{
            transform: `rotate(${-90 + gaugePercent * 1.8}deg)`,
          }} />
        </div>
        <div className="risk-gauge-value" style={{ color: riskColors[risk.risk_level_current] }}>
          {gaugePercent}%
        </div>
      </div>

      {/* Risk Levels Row */}
      <div className="risk-levels-row">
        <div className="risk-level-item">
          <div className="risk-level-label">Current</div>
          <span className={`badge ${riskBadgeClass[risk.risk_level_current]}`}>
            {risk.risk_level_current}
          </span>
        </div>
        <div className="risk-level-item">
          <div className="risk-level-label">Tomorrow</div>
          <span className={`badge ${riskBadgeClass[risk.risk_level_next_day]}`}>
            {risk.risk_level_next_day}
          </span>
        </div>
        <div className="risk-level-item">
          <div className="risk-level-label">5-Day Trend</div>
          <span className="badge badge-trend">
            {trendIcons[risk.risk_trend_3day]} {risk.risk_trend_3day}
          </span>
        </div>
      </div>

      {/* Rationale */}
      <div className="rationale-box">
        "{risk.rationale}"
      </div>

      {/* 5-Day Forecast Timeline */}
      {dailyForecast.length > 0 && (
        <div className="forecast-timeline-section">
          <div className="timeline-header">
            <span className="icon">📅</span>
            <span>5-Day Risk Timeline</span>
          </div>

          {/* Risk sparkline bar */}
          <div className="risk-sparkline">
            {dailyForecast.map((day, i) => (
              <div key={i} className="spark-col" style={{ animationDelay: `${i * 100}ms` }}>
                <div className="spark-bar-track">
                  <div
                    className="spark-bar-fill"
                    style={{
                      height: `${Math.max(8, day.risk_score * 100)}%`,
                      background: riskColors[day.risk_level],
                      animationDelay: `${i * 120 + 200}ms`,
                    }}
                  />
                </div>
                <div className="spark-label">{day.day_name}</div>
              </div>
            ))}
          </div>

          {/* Daily cards */}
          <div className="forecast-timeline">
            {dailyForecast.map((day, i) => (
              <div
                key={i}
                className={`timeline-day-card timeline-day-${day.risk_level.toLowerCase()}`}
                style={{ animationDelay: `${i * 80}ms` }}
              >
                <div className="timeline-day-header">
                  <div className="timeline-day-info">
                    <span className="timeline-day-name">{day.day_name}</span>
                    <span className="timeline-day-date">
                      {new Date(day.date).toLocaleDateString('en', { month: 'short', day: 'numeric' })}
                    </span>
                  </div>
                  <div className="timeline-day-weather">
                    <span className="timeline-weather-icon">
                      {getWeatherIcon(day.weather_summary)}
                    </span>
                    <span className="timeline-temp">
                      {day.temp_high?.toFixed(0)}°/{day.temp_low?.toFixed(0)}°
                    </span>
                  </div>
                  <span className={`badge ${riskBadgeClass[day.risk_level]}`} style={{ fontSize: '0.65rem', padding: '2px 10px' }}>
                    {day.risk_level} · {Math.round(day.risk_score * 100)}%
                  </span>
                </div>
                <div className="timeline-day-instruction">
                  {day.instruction}
                </div>
                <div className="timeline-day-meta">
                  <span>💧 {day.humidity}%</span>
                  <span>🌧️ {day.rain_probability}%</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Contributing Factors */}
      {risk.contributing_factors?.length > 0 && (
        <div className="factors-section">
          <div className="factors-header">Contributing Factors</div>
          <div className="factors-list">
            {risk.contributing_factors.map((f, i) => (
              <div key={i} className="factor-item">
                <span className="factor-name">{f.factor}</span>
                <span className="factor-value">{f.value}</span>
                <span className={`badge badge-${f.impact.toLowerCase() === 'high' ? 'high' : f.impact.toLowerCase() === 'medium' ? 'medium' : 'healthy'}`} style={{ fontSize: '0.65rem', padding: '2px 8px' }}>
                  {f.impact}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

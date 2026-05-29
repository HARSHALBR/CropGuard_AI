/**
 * Weather Panel — Current conditions + 3-day forecast.
 */
export default function WeatherPanel({ weather }) {
  if (!weather) {
    return (
      <div className="card">
        <div className="card-title">
          <span className="icon">🌤️</span> Weather
        </div>
        <div className="alert-box alert-info">
          <span className="alert-icon">ℹ️</span>
          <div>Weather data unavailable. Showing detection results only.</div>
        </div>
      </div>
    )
  }

  const weatherIcons = {
    'Clear': '☀️',
    'Partly Cloudy': '⛅',
    'Cloudy': '☁️',
    'Overcast': '☁️',
    'Rain': '🌧️',
    'Rain Likely': '🌧️',
    'Rain likely': '🌧️',
    'Thunderstorms': '⛈️',
    'Light Rain': '🌦️',
    'Snow': '🌨️',
    'Drizzle': '🌦️',
  }

  const getIcon = (desc) => {
    for (const [key, icon] of Object.entries(weatherIcons)) {
      if (desc?.toLowerCase().includes(key.toLowerCase())) return icon
    }
    return '🌤️'
  }

  const current = weather.current

  return (
    <div className="card">
      <div className="card-title">
        <span className="icon">🌤️</span>
        Weather Conditions
        {weather.is_fallback && (
          <span className="badge badge-low" style={{ marginLeft: 'auto', fontSize: '0.65rem' }}>
            DEMO DATA
          </span>
        )}
      </div>

      <div style={{ fontSize: 'var(--fs-small)', color: 'var(--color-text-secondary)', marginBottom: 'var(--space-md)' }}>
        📍 {weather.location}
      </div>

      {/* Current Weather */}
      <div className="weather-current">
        <div className="weather-stat">
          <span className="stat-icon">🌡️</span>
          <div>
            <div className="stat-value">{current.temperature}°C</div>
            <div className="stat-label">Temperature</div>
          </div>
        </div>
        <div className="weather-stat">
          <span className="stat-icon">💧</span>
          <div>
            <div className="stat-value">{current.humidity}%</div>
            <div className="stat-label">Humidity</div>
          </div>
        </div>
        <div className="weather-stat">
          <span className="stat-icon">🌧️</span>
          <div>
            <div className="stat-value">{current.precipitation} mm</div>
            <div className="stat-label">Precipitation</div>
          </div>
        </div>
        <div className="weather-stat">
          <span className="stat-icon">💨</span>
          <div>
            <div className="stat-value">{current.wind_speed} km/h</div>
            <div className="stat-label">Wind Speed</div>
          </div>
        </div>
      </div>

      {/* 5-Day Forecast */}
      {weather.forecast?.length > 0 && (
        <>
          <div style={{ fontSize: 'var(--fs-xs)', fontWeight: 600, color: 'var(--color-text-secondary)', marginTop: 'var(--space-md)', marginBottom: 'var(--space-sm)', textTransform: 'uppercase', letterSpacing: '0.06em' }}>
            {weather.forecast.length}-Day Forecast
          </div>
          <div className="forecast-row forecast-row-5">
            {weather.forecast.map((day, i) => (
              <div key={i} className="forecast-day" style={{ animationDelay: `${i * 60}ms` }}>
                <div className="day-name">
                  {new Date(day.date).toLocaleDateString('en', { weekday: 'short' })}
                </div>
                <div className="day-icon">{getIcon(day.description)}</div>
                <div className="day-temp">
                  {day.temp_high}° / {day.temp_low}°
                </div>
                <div className="day-humidity">
                  💧 {day.humidity}%
                </div>
                <div className="day-humidity">
                  🌧️ {day.rain_probability}%
                </div>
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  )
}

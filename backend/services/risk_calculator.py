"""
CropGuard AI — Risk Calculator
Implements the rule-based disease spread risk engine from PRD Section 14.3.
Enhanced with 5-day per-day risk forecast and actionable daily instructions.
"""

from datetime import datetime
from api.schemas import RiskResponse, ContributingFactor, ForecastDay, DailyRiskForecast


# ---------------------------------------------------------------------------
# Per-day risk calculation for forecast timeline
# ---------------------------------------------------------------------------
def _calculate_day_risk(day: ForecastDay, severity_score: float) -> tuple:
    """
    Calculate risk score for a single forecast day.
    Returns (risk_score, risk_level).
    """
    score = 0.0

    # Humidity contribution
    if day.humidity > 80:
        score += 0.28
    elif day.humidity > 65:
        score += 0.16
    elif day.humidity > 50:
        score += 0.06

    # Rain contribution
    if day.rain_probability > 70:
        score += 0.28
    elif day.rain_probability > 40:
        score += 0.14
    elif day.rain_probability > 20:
        score += 0.06

    # Temperature contribution (sweet spot for fungal growth: 20-30°C)
    avg_temp = (day.temp_high + day.temp_low) / 2
    if 20 <= avg_temp <= 30:
        score += 0.18
    elif 15 <= avg_temp < 20 or 30 < avg_temp <= 35:
        score += 0.09

    # Wind contribution
    if day.wind_speed > 25:
        score += 0.08
    elif day.wind_speed > 12:
        score += 0.04

    # Carry forward current infection severity
    score += severity_score * 0.7

    score = min(score, 1.0)

    if score >= 0.60:
        risk_level = "High"
    elif score >= 0.30:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    return round(score, 2), risk_level


def _generate_daily_instruction(
    risk_level: str,
    day: ForecastDay,
    severity: str,
    day_index: int,
) -> str:
    """Generate specific actionable instruction for a forecast day."""
    avg_temp = (day.temp_high + day.temp_low) / 2

    if risk_level == "High":
        if day.rain_probability > 60:
            return f"⚠️ Apply protective fungicide BEFORE rain ({day.rain_probability}% chance). Avoid field work during downpour."
        elif day.humidity > 80:
            return f"⚠️ Very high humidity ({day.humidity}%) — inspect all flagged zones. Ensure drainage is clear."
        elif severity in ("Medium", "High"):
            return "⚠️ High-risk day. Begin or continue treatment. Re-scan affected areas for progression tracking."
        else:
            return "⚠️ Weather favors disease spread. Increase monitoring and prepare preventive treatments."

    elif risk_level == "Medium":
        if day.rain_probability > 40:
            return f"🔍 Rain possible ({day.rain_probability}%). Monitor field moisture. Delay irrigation if rain is expected."
        elif day.humidity > 65:
            return f"🔍 Elevated humidity ({day.humidity}%). Scout field borders and low-lying areas for early signs."
        elif 22 <= avg_temp <= 28:
            return f"🔍 Warm conditions ({avg_temp:.0f}°C avg) favor pathogen activity. Schedule inspection within 48 hours."
        else:
            return "🔍 Moderate risk — maintain regular monitoring schedule. Check weather updates."

    else:  # Low
        if day_index <= 1:
            return "✅ Favorable conditions. Good day for field work, spraying, or scouting."
        elif day.rain_probability < 15 and day.humidity < 55:
            return "✅ Dry and clear. Low disease pressure — ideal for preventive maintenance."
        else:
            return "✅ Low risk. Continue routine monitoring. No immediate action required."


def _build_daily_forecasts(
    forecast: list[ForecastDay],
    severity_score: float,
    severity: str,
) -> list[DailyRiskForecast]:
    """Build the 5-day risk forecast timeline with per-day instructions."""
    daily_forecasts = []

    for i, day in enumerate(forecast[:5]):
        risk_score, risk_level = _calculate_day_risk(day, severity_score)
        instruction = _generate_daily_instruction(risk_level, day, severity, i)

        # Parse day name from date
        try:
            dt = datetime.strptime(day.date, "%Y-%m-%d")
            day_name = dt.strftime("%a")
        except Exception:
            day_name = f"Day {i + 1}"

        weather_summary = f"{day.description}, {day.temp_high:.0f}°/{day.temp_low:.0f}°"

        daily_forecasts.append(DailyRiskForecast(
            date=day.date,
            day_name=day_name,
            risk_score=risk_score,
            risk_level=risk_level,
            instruction=instruction,
            weather_summary=weather_summary,
            temp_high=day.temp_high,
            temp_low=day.temp_low,
            humidity=day.humidity,
            rain_probability=day.rain_probability,
        ))

    return daily_forecasts


# ---------------------------------------------------------------------------
# Risk calculation (exact implementation of PRD Section 14.3)
# ---------------------------------------------------------------------------
def calculate_risk_score(
    weather: dict,
    detection_severity: str,
    forecast: list[ForecastDay] | None = None,
) -> RiskResponse:
    """
    Calculate disease spread risk score (0.0–1.0).

    Args:
        weather: dict with temperature, humidity, precipitation, wind_speed, rain_probability
        detection_severity: "Healthy" / "Low" / "Medium" / "High"
        forecast: Optional list of forecast days for trend calculation

    Returns:
        RiskResponse with score, level, trend, rationale, factors, and daily_forecast
    """
    score = 0.0
    factors: list[ContributingFactor] = []

    # --- Factor 1: Humidity (weight: 0.25) ---
    humidity = weather.get("humidity", 50)
    if humidity > 80:
        score += 0.25
        factors.append(ContributingFactor(
            factor="Humidity", value=f"{humidity}%",
            impact="High", detail="Very high humidity favors fungal growth",
        ))
    elif humidity > 60:
        score += 0.15
        factors.append(ContributingFactor(
            factor="Humidity", value=f"{humidity}%",
            impact="Medium", detail="Elevated humidity increases disease risk",
        ))
    elif humidity > 50:
        score += 0.05
        factors.append(ContributingFactor(
            factor="Humidity", value=f"{humidity}%",
            impact="Low", detail="Moderate humidity — monitor if rising",
        ))

    # --- Factor 2: Temperature (weight: 0.20) ---
    temp = weather.get("temperature", 25)
    if 20 <= temp <= 30:
        score += 0.20
        factors.append(ContributingFactor(
            factor="Temperature", value=f"{temp}°C",
            impact="High", detail="Optimal temperature range for fungal pathogens",
        ))
    elif (15 <= temp < 20) or (30 < temp <= 35):
        score += 0.10
        factors.append(ContributingFactor(
            factor="Temperature", value=f"{temp}°C",
            impact="Medium", detail="Moderate temperature — some pathogens active",
        ))
    else:
        factors.append(ContributingFactor(
            factor="Temperature", value=f"{temp}°C",
            impact="Low", detail="Temperature outside typical pathogen range",
        ))

    # --- Factor 3: Precipitation / Rain Forecast (weight: 0.25) ---
    rain_prob = weather.get("rain_probability", 0)
    precipitation = weather.get("precipitation", 0)
    if precipitation > 5 or rain_prob > 70:
        score += 0.25
        factors.append(ContributingFactor(
            factor="Rainfall",
            value=f"{precipitation}mm / {rain_prob}% probability",
            impact="High", detail="Rain promotes spore splash and leaf wetness",
        ))
    elif precipitation > 0 or rain_prob > 30:
        score += 0.12
        factors.append(ContributingFactor(
            factor="Rainfall",
            value=f"{precipitation}mm / {rain_prob}% probability",
            impact="Medium", detail="Some rainfall expected — increases moisture risk",
        ))

    # --- Factor 4: Wind Speed (weight: 0.10) ---
    wind = weather.get("wind_speed", 10)
    if wind > 25:
        score += 0.10
        factors.append(ContributingFactor(
            factor="Wind", value=f"{wind} km/h",
            impact="High", detail="Strong winds can spread disease spores to new areas",
        ))
    elif wind > 10:
        score += 0.05
        factors.append(ContributingFactor(
            factor="Wind", value=f"{wind} km/h",
            impact="Medium", detail="Moderate winds may assist spore dispersal",
        ))

    # --- Factor 5: Current Detection Severity (weight: 0.20) ---
    severity_scores = {"Healthy": 0.0, "Low": 0.08, "Medium": 0.15, "High": 0.20}
    sev_score = severity_scores.get(detection_severity, 0.0)
    score += sev_score
    if sev_score > 0:
        impact = "High" if sev_score >= 0.15 else "Medium"
        factors.append(ContributingFactor(
            factor="Current Infection", value=detection_severity,
            impact=impact,
            detail=f"Existing {detection_severity.lower()} severity infection is a disease source",
        ))

    # --- Determine Risk Level ---
    score = min(score, 1.0)
    if score >= 0.65:
        risk_level = "High"
    elif score >= 0.35:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    # --- Next-day risk (from forecast) ---
    next_day_risk = risk_level
    if forecast and len(forecast) > 0:
        next_day = forecast[0]
        next_score = 0.0
        if next_day.humidity > 75:
            next_score += 0.25
        elif next_day.humidity > 60:
            next_score += 0.15
        if next_day.rain_probability > 60:
            next_score += 0.25
        elif next_day.rain_probability > 30:
            next_score += 0.12
        next_score += sev_score  # Current severity carries forward

        if next_score >= 0.55:
            next_day_risk = "High"
        elif next_score >= 0.30:
            next_day_risk = "Medium"
        else:
            next_day_risk = "Low"

    # --- 3-day trend ---
    risk_order = {"Low": 0, "Medium": 1, "High": 2}
    current_order = risk_order[risk_level]
    next_order = risk_order[next_day_risk]

    if next_order > current_order:
        trend = "Increasing"
    elif next_order < current_order:
        trend = "Decreasing"
    else:
        trend = "Stable"

    # Check forecast for sustained high risk
    if forecast and len(forecast) >= 2:
        high_days = sum(1 for f in forecast[:3] if f.humidity > 75 or f.rain_probability > 60)
        if high_days >= 2:
            trend = "Increasing"

    # --- Generate rationale ---
    rationale = _generate_rationale(risk_level, factors, weather, detection_severity)

    # --- Build 5-day daily forecast ---
    daily_forecast = []
    if forecast:
        daily_forecast = _build_daily_forecasts(forecast, sev_score, detection_severity)

    return RiskResponse(
        risk_score=round(score, 2),
        risk_level_current=risk_level,
        risk_level_next_day=next_day_risk,
        risk_trend_3day=trend,
        rationale=rationale,
        contributing_factors=factors,
        daily_forecast=daily_forecast,
    )


def _generate_rationale(
    risk_level: str,
    factors: list[ContributingFactor],
    weather: dict,
    severity: str,
) -> str:
    """Generate plain-language rationale for the risk assessment."""
    humidity = weather.get("humidity", 50)
    temp = weather.get("temperature", 25)
    rain_prob = weather.get("rain_probability", 0)

    if risk_level == "High":
        parts = []
        if humidity > 75:
            parts.append(f"High humidity ({humidity}%)")
        if rain_prob > 60:
            parts.append(f"{rain_prob}% rain probability")
        if 20 <= temp <= 30:
            parts.append(f"warm temperatures ({temp}°C)")

        conditions = " combined with ".join(parts) if parts else "Multiple risk factors"
        severity_note = ""
        if severity in ("Medium", "High"):
            severity_note = f" Current {severity.lower()}-severity infection detected — immediate attention recommended."

        return (
            f"{conditions} create ideal conditions for fungal disease spread."
            f"{severity_note}"
        )

    elif risk_level == "Medium":
        return (
            f"Moderate humidity ({humidity}%) with some rainfall expected. "
            f"Temperature ({temp}°C) is within the fungal growth range. "
            f"Monitor closely over the next 48 hours."
        )

    else:
        return (
            f"Dry conditions with humidity at {humidity}% and low rainfall probability. "
            f"Current temperatures ({temp}°C) reduce pathogen activity. "
            f"Risk of disease spread is low."
        )

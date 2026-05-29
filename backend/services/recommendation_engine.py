"""
CropGuard AI — Recommendation Engine
Maps (severity × risk) combinations to farmer-friendly actionable advice.
Implements PRD Section 15.
"""

from api.schemas import Recommendation


# ---------------------------------------------------------------------------
# Recommendation matrix (PRD Section 15.1)
# ---------------------------------------------------------------------------
RECOMMENDATION_MATRIX: dict[tuple[str, str], list[dict]] = {
    # (severity, risk) → list of recommendations

    # --- Healthy crop ---
    ("Healthy", "Low"): [
        {
            "urgency": "LOW", "icon": "✅",
            "action": "No action needed. Your crop looks healthy!",
            "detail": "Continue regular monitoring with periodic drone scans every 1-2 weeks.",
        },
    ],
    ("Healthy", "Medium"): [
        {
            "urgency": "LOW", "icon": "🌤️",
            "action": "Weather conditions favor disease. Increase scan frequency.",
            "detail": "Warm, humid conditions ahead. Scan again in 3-5 days to catch any early signs.",
        },
        {
            "urgency": "LOW", "icon": "📊",
            "action": "Monitor humidity levels over the next 48 hours.",
            "detail": "Disease risk increases significantly when humidity stays above 80% for extended periods.",
        },
    ],
    ("Healthy", "High"): [
        {
            "urgency": "MEDIUM", "icon": "🌧️",
            "action": "High-risk weather ahead. Pre-scan your field before expected rain.",
            "detail": "Rain and high humidity can trigger rapid disease onset. Baseline scan now will help detect changes early.",
        },
        {
            "urgency": "LOW", "icon": "🛡️",
            "action": "Consider applying preventive fungicide as a precaution.",
            "detail": "Weather conditions are ideal for fungal growth. Preventive treatment can protect healthy crops.",
        },
    ],

    # --- Low severity ---
    ("Low", "Low"): [
        {
            "urgency": "LOW", "icon": "👀",
            "action": "Monitor the affected areas. Re-scan in 5-7 days.",
            "detail": "Low-level infection detected with favorable weather. Keep an eye on progression.",
        },
    ],
    ("Low", "Medium"): [
        {
            "urgency": "MEDIUM", "icon": "🔍",
            "action": "Inspect the flagged areas within 48 hours.",
            "detail": "Low infection now, but weather conditions may worsen it. Early inspection prevents spread.",
        },
        {
            "urgency": "LOW", "icon": "🌡️",
            "action": "Watch weather forecasts closely this week.",
            "detail": "Rising humidity and rain probability could escalate the infection quickly.",
        },
    ],
    ("Low", "High"): [
        {
            "urgency": "HIGH", "icon": "⚠️",
            "action": "Inspect the affected areas within 24 hours.",
            "detail": "High-risk weather will likely worsen the infection. Act before conditions deteriorate.",
        },
        {
            "urgency": "MEDIUM", "icon": "💊",
            "action": "Prepare preventive treatment for application before rain.",
            "detail": "Apply fungicide or appropriate treatment before the forecasted rainfall to limit spread.",
        },
    ],

    # --- Medium severity ---
    ("Medium", "Low"): [
        {
            "urgency": "MEDIUM", "icon": "🔍",
            "action": "Inspect the flagged zones within 3 days.",
            "detail": "Medium infection detected. Favorable weather gives you time, but don't delay too long.",
        },
        {
            "urgency": "LOW", "icon": "📸",
            "action": "Schedule a follow-up drone scan in 3-5 days.",
            "detail": "Track whether the infection is spreading or stabilizing.",
        },
    ],
    ("Medium", "Medium"): [
        {
            "urgency": "HIGH", "icon": "⚠️",
            "action": "Inspect the affected areas immediately. Consider preventive treatment.",
            "detail": "Medium infection with worsening weather. This combination can lead to rapid escalation.",
        },
        {
            "urgency": "MEDIUM", "icon": "👨‍🌾",
            "action": "Contact an agronomist for treatment recommendations.",
            "detail": "Professional guidance can help you choose the right treatment method and timing.",
        },
        {
            "urgency": "LOW", "icon": "📸",
            "action": "Schedule daily monitoring scans this week.",
            "detail": "Frequent scans will help you track whether treatment is working.",
        },
    ],
    ("Medium", "High"): [
        {
            "urgency": "CRITICAL", "icon": "🚨",
            "action": "Begin treatment of the affected areas immediately.",
            "detail": "Medium severity infection combined with high-risk weather creates urgent conditions. Delay increases crop loss significantly.",
        },
        {
            "urgency": "HIGH", "icon": "📸",
            "action": "Schedule a follow-up scan within 24 hours.",
            "detail": "Rain is expected which may accelerate spread. Track changes daily.",
        },
        {
            "urgency": "MEDIUM", "icon": "👨‍🌾",
            "action": "Contact an agronomist for disease-specific treatment advice.",
            "detail": "Professional assessment will confirm the diagnosis and guide targeted treatment.",
        },
    ],

    # --- High severity ---
    ("High", "Low"): [
        {
            "urgency": "HIGH", "icon": "⚠️",
            "action": "Inspect and treat the infected areas immediately.",
            "detail": "High severity infection requires immediate action even in dry weather.",
        },
        {
            "urgency": "MEDIUM", "icon": "👨‍🌾",
            "action": "Contact an agronomist urgently for treatment plan.",
            "detail": "Significant crop damage detected. Expert advice is critical for recovery.",
        },
    ],
    ("High", "Medium"): [
        {
            "urgency": "CRITICAL", "icon": "🚨",
            "action": "Begin emergency treatment of all affected zones now.",
            "detail": "High severity with worsening weather. Every hour of delay increases crop loss.",
        },
        {
            "urgency": "HIGH", "icon": "👨‍🌾",
            "action": "Contact an agronomist immediately.",
            "detail": "The infection is severe. Professional intervention is essential.",
        },
        {
            "urgency": "MEDIUM", "icon": "📸",
            "action": "Scan surrounding fields to check for spread.",
            "detail": "High-severity infections can spread to neighboring areas, especially with wind.",
        },
    ],
    ("High", "High"): [
        {
            "urgency": "CRITICAL", "icon": "🆘",
            "action": "EMERGENCY: Begin treatment of all detected infection zones immediately.",
            "detail": "Critical situation — high severity infection with ideal conditions for rapid spread. Maximum urgency required.",
        },
        {
            "urgency": "CRITICAL", "icon": "📞",
            "action": "Call an agricultural expert or extension officer NOW.",
            "detail": "This level of infection with current weather conditions risks total crop loss without expert intervention.",
        },
        {
            "urgency": "HIGH", "icon": "📸",
            "action": "Schedule daily drone scans to track treatment effectiveness.",
            "detail": "Monitor progress daily. If treatment isn't working within 48 hours, escalate immediately.",
        },
        {
            "urgency": "MEDIUM", "icon": "📊",
            "action": "Monitor humidity levels — risk increases above 80%.",
            "detail": f"If humidity rises further, spread rate will accelerate. Consider protective measures for unaffected zones.",
        },
    ],
}


# ---------------------------------------------------------------------------
# Main recommendation generator
# ---------------------------------------------------------------------------
def generate_recommendations(
    severity: str,
    risk_level: str,
    disease_type: str | None = None,
) -> list[Recommendation]:
    """
    Generate actionable recommendations based on severity and risk level.

    Args:
        severity: "Healthy" / "Low" / "Medium" / "High"
        risk_level: "Low" / "Medium" / "High"
        disease_type: Optional disease name for context-specific advice

    Returns:
        List of Recommendation objects ordered by priority
    """
    key = (severity, risk_level)
    templates = RECOMMENDATION_MATRIX.get(key, RECOMMENDATION_MATRIX[("Healthy", "Low")])

    recommendations = []
    for i, tmpl in enumerate(templates):
        action = tmpl["action"]
        detail = tmpl["detail"]

        # Add disease-specific context if available
        if disease_type and i == 0 and severity not in ("Healthy",):
            detail = f"Detected pattern suggests {disease_type}. {detail}"

        recommendations.append(
            Recommendation(
                priority=i + 1,
                urgency=tmpl["urgency"],
                icon=tmpl["icon"],
                action=action,
                detail=detail,
            )
        )

    return recommendations

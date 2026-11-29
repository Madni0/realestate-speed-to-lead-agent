"""Transparent lead scoring.

Every point is explained in `reasons`, so an agent can see *why* a lead is hot.
The rules are deliberately simple and easy to tune for a specific agency.
"""
from .models import Lead, Timeline

HOT_THRESHOLD = 70
WARM_THRESHOLD = 40

TIMELINE_POINTS = {
    Timeline.now: 35,
    Timeline.soon: 20,
    Timeline.later: 10,
    Timeline.browsing: 0,
}

# Phrases that usually mean the person is ready to act.
INTENT_PHRASES = (
    "viewing", "tour", "visit", "see the property", "ready to",
    "make an offer", "offer", "this week", "asap", "urgent", "cash",
)


def score_lead(lead: Lead) -> tuple[int, str, list[str]]:
    """Return (score 0-100, tier, reasons)."""
    score = 0
    reasons: list[str] = []

    points = TIMELINE_POINTS[lead.timeline]
    if points:
        score += points
        reasons.append(f"+{points} timeline: {lead.timeline.value}")

    if lead.pre_approved:
        score += 20
        reasons.append("+20 pre-approved or cash buyer")

    if lead.budget:
        score += 15
        reasons.append(f"+15 budget shared (${lead.budget:,})")

    text = lead.message.lower()
    matched = [p for p in INTENT_PHRASES if p in text]
    if matched:
        score += 15
        reasons.append(f"+15 ready-to-act wording: {', '.join(matched[:3])}")

    if lead.phone:
        score += 10
        reasons.append("+10 phone number provided")

    if lead.source.lower() == "referral":
        score += 5
        reasons.append("+5 referral source")

    score = min(score, 100)
    if score >= HOT_THRESHOLD:
        tier = "hot"
    elif score >= WARM_THRESHOLD:
        tier = "warm"
    else:
        tier = "cold"
    return score, tier, reasons

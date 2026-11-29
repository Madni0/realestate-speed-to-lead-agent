"""Follow-up cadence per tier.

Hot leads get fast, frequent touches. Cold leads get a slow nurture so they
are not forgotten when they become ready months later.
"""
from datetime import datetime, timedelta

from .models import FollowUpStep

CADENCE = {
    "hot": [
        (timedelta(minutes=0), "call", "Agent calls the lead now"),
        (timedelta(hours=2), "sms", "Confirm viewing time"),
        (timedelta(days=1), "email", "Send matching listings"),
        (timedelta(days=3), "call", "Check in and book next step"),
    ],
    "warm": [
        (timedelta(days=1), "email", "Share 3 listings that match"),
        (timedelta(days=3), "sms", "Ask if they want a viewing"),
        (timedelta(days=7), "email", "Local market update"),
        (timedelta(days=14), "call", "Personal check-in"),
    ],
    "cold": [
        (timedelta(days=7), "email", "Helpful buyer/seller guide"),
        (timedelta(days=30), "email", "Monthly market update"),
        (timedelta(days=60), "email", "Ask if plans have changed"),
    ],
}


def plan_follow_ups(tier: str, start: datetime) -> list[FollowUpStep]:
    return [
        FollowUpStep(send_at=start + delay, channel=channel, note=note)
        for delay, channel, note in CADENCE[tier]
    ]

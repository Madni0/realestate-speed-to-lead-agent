from datetime import datetime, timezone

from app.followup import plan_follow_ups
from app.messages import template_reply
from app.models import Lead
from app.scoring import score_lead


def make(**kw):
    base = {"name": "Test User", "email": "t@example.com"}
    base.update(kw)
    return Lead(**base)


def test_ready_buyer_is_hot():
    lead = make(timeline="0-30 days", pre_approved=True, budget=400000,
                phone="+1 555", message="Can we book a viewing this week?")
    score, tier, reasons = score_lead(lead)
    assert tier == "hot"
    assert score >= 70
    assert any("pre-approved" in r for r in reasons)


def test_browser_is_cold():
    score, tier, _ = score_lead(make(message="just looking"))
    assert tier == "cold"
    assert score < 40


def test_mid_lead_is_warm():
    _, tier, _ = score_lead(make(timeline="1-3 months", budget=500000, phone="1"))
    assert tier == "warm"


def test_score_never_exceeds_100():
    lead = make(timeline="0-30 days", pre_approved=True, budget=1, phone="1",
                source="referral", message="cash offer asap viewing")
    assert score_lead(lead)[0] <= 100


def test_every_point_is_explained():
    lead = make(timeline="1-3 months", phone="1")
    score, _, reasons = score_lead(lead)
    explained = sum(int(r.split()[0]) for r in reasons)
    assert explained == score


def test_hot_follow_up_starts_immediately():
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    steps = plan_follow_ups("hot", start)
    assert steps[0].send_at == start and steps[0].channel == "call"


def test_cold_nurture_lasts_two_months():
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    steps = plan_follow_ups("cold", start)
    assert (steps[-1].send_at - start).days == 60


def test_template_reply_is_personal():
    reply = template_reply(make(name="Sarah Collins", location="Austin"), "warm")
    assert reply.startswith("Hi Sarah") and "Austin" in reply

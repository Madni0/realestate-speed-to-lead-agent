"""Real Estate Speed-to-Lead Agent - FastAPI service.

POST /leads   receive a lead, score it, reply instantly, alert on hot leads
GET  /leads   list processed leads (newest first)
GET  /health  health check
GET  /dashboard live dashboard
"""
import os
import time
import uuid
from datetime import datetime, timezone

import httpx
from fastapi import FastAPI

from .dashboard import router as dashboard_router
from .followup import plan_follow_ups
from .messages import build_reply
from .models import Lead, LeadResult
from .scoring import score_lead

app = FastAPI(title="Real Estate Speed-to-Lead Agent", version="1.0.0")
app.include_router(dashboard_router)
LEADS: list[LeadResult] = []  # in-memory store; swap for a DB or Google Sheet


def alert_agent(result: LeadResult) -> bool:
    """Send hot leads to the agent (Slack, WhatsApp gateway, n8n webhook...)."""
    url = os.getenv("AGENT_WEBHOOK_URL")
    if not url:
        return False
    try:
        httpx.post(url, json={
            "text": f"HOT lead: {result.lead.name} ({result.score}/100) "
                    f"{result.lead.phone or result.lead.email}",
            "lead_id": result.id,
        }, timeout=5).raise_for_status()
        return True
    except Exception:
        return False


@app.get("/health")
def health():
    return {"status": "ok", "leads_processed": len(LEADS)}


@app.post("/leads", response_model=LeadResult)
def receive_lead(lead: Lead):
    started = time.perf_counter()
    now = datetime.now(timezone.utc)
    score, tier, reasons = score_lead(lead)
    reply, source = build_reply(lead, tier)
    result = LeadResult(
        id=uuid.uuid4().hex[:8],
        received_at=now,
        lead=lead,
        score=score,
        tier=tier,
        reasons=reasons,
        reply=reply,
        reply_source=source,
        agent_alerted=False,
        follow_ups=plan_follow_ups(tier, now),
        response_seconds=0.0,
    )
    if tier == "hot":
        result.agent_alerted = alert_agent(result)
    result.response_seconds = round(time.perf_counter() - started, 4)
    LEADS.insert(0, result)
    return result


@app.get("/leads", response_model=list[LeadResult])
def list_leads(tier: str | None = None):
    return [r for r in LEADS if tier is None or r.tier == tier]

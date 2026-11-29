"""Instant first reply.

If OPENAI_API_KEY is set, an LLM writes a short personal reply. If not, or if
the API fails, a template is used, so the lead always gets an answer.
"""
import os

import httpx

from .models import Lead

AGENCY_NAME = os.getenv("AGENCY_NAME", "our team")

TEMPLATES = {
    "hot": (
        "Hi {first}, thanks for reaching out! I can see you're ready to move{where}. "
        "One of our agents will call you in the next few minutes{phone_note}. "
        "Is there a time today that works best for a viewing?"
    ),
    "warm": (
        "Hi {first}, thanks for your message! I'll send you a few properties{where} "
        "that match what you're looking for. What matters most to you: location, "
        "size or price?"
    ),
    "cold": (
        "Hi {first}, thanks for getting in touch with {agency}. Whenever you're ready, "
        "we're happy to help{where}. Would a short monthly market update be useful?"
    ),
}


def template_reply(lead: Lead, tier: str) -> str:
    first = lead.name.split()[0]
    where = f" in {lead.location}" if lead.location else ""
    phone_note = f" on {lead.phone}" if lead.phone else ""
    return TEMPLATES[tier].format(
        first=first, where=where, phone_note=phone_note, agency=AGENCY_NAME
    )


def llm_reply(lead: Lead, tier: str, timeout: float = 8.0) -> str | None:
    key = os.getenv("OPENAI_API_KEY")
    if not key:
        return None
    prompt = (
        f"You are a friendly real estate assistant for {AGENCY_NAME}. Write a reply "
        f"of at most 3 sentences to this {tier} lead. Be warm, specific and end "
        f"with one question. Never promise prices or availability.\n\n"
        f"Name: {lead.name}\nIntent: {lead.intent.value}\nTimeline: "
        f"{lead.timeline.value}\nLocation: {lead.location}\nMessage: {lead.message}"
    )
    try:
        r = httpx.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {key}"},
            json={
                "model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 120,
            },
            timeout=timeout,
        )
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"].strip()
    except Exception:
        return None  # fall back to the template


def build_reply(lead: Lead, tier: str) -> tuple[str, str]:
    text = llm_reply(lead, tier)
    if text:
        return text, "llm"
    return template_reply(lead, tier), "template"

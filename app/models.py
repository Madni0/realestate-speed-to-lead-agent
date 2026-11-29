"""Data models for incoming leads and the agent's decisions."""
from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class Intent(str, Enum):
    buy = "buy"
    sell = "sell"
    rent = "rent"


class Timeline(str, Enum):
    now = "0-30 days"
    soon = "1-3 months"
    later = "3-6 months"
    browsing = "just browsing"


class Lead(BaseModel):
    """A lead as it arrives from a website form, portal or ad."""

    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    phone: Optional[str] = Field(None, max_length=30)
    intent: Intent = Intent.buy
    timeline: Timeline = Timeline.browsing
    budget: Optional[int] = Field(None, ge=0, description="Budget in USD")
    pre_approved: bool = Field(False, description="Mortgage pre-approved or cash buyer")
    location: Optional[str] = Field(None, max_length=100)
    source: str = Field("website", max_length=50)
    message: str = Field("", max_length=2000)


class FollowUpStep(BaseModel):
    send_at: datetime
    channel: str
    note: str


class LeadResult(BaseModel):
    """What the agent decided for one lead."""

    id: str
    received_at: datetime
    lead: Lead
    score: int
    tier: str
    reasons: list[str]
    reply: str
    reply_source: str
    agent_alerted: bool
    follow_ups: list[FollowUpStep]
    response_seconds: float

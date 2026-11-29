import json
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import LEADS, app

client = TestClient(app)
SAMPLES = json.loads((Path(__file__).parent.parent / "samples/leads.json").read_text())


def setup_function():
    LEADS.clear()


def test_health():
    assert client.get("/health").json()["status"] == "ok"


def test_post_lead_returns_reply_and_plan():
    r = client.post("/leads", json=SAMPLES[0])
    assert r.status_code == 200
    body = r.json()
    assert body["tier"] == "hot"
    assert body["reply"].startswith("Hi Sarah")
    assert len(body["follow_ups"]) == 4
    assert body["response_seconds"] < 1


def test_invalid_email_rejected():
    r = client.post("/leads", json={"name": "X", "email": "not-an-email"})
    assert r.status_code == 422


def test_filter_by_tier():
    for s in SAMPLES:
        client.post("/leads", json=s)
    hot = client.get("/leads", params={"tier": "hot"}).json()
    assert hot and all(l["tier"] == "hot" for l in hot)
    assert len(client.get("/leads").json()) == len(SAMPLES)


def test_dashboard_page():
    r = client.get("/dashboard")
    assert r.status_code == 200 and "Speed-to-Lead Dashboard" in r.text

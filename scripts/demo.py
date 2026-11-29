"""Run the sample leads through the agent and save a results report.

Usage:  python -m scripts.demo
Writes: docs/demo-results.json and prints a summary table.
"""
import json
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app

ROOT = Path(__file__).resolve().parent.parent


def main():
    client = TestClient(app)
    leads = json.loads((ROOT / "samples/leads.json").read_text())
    results = [client.post("/leads", json=lead).json() for lead in leads]

    print(f"{'Lead':<16}{'Score':>6}  {'Tier':<5} {'Reply in':>9}  Next step")
    print("-" * 72)
    for r in results:
        step = r["follow_ups"][0]
        print(f"{r['lead']['name']:<16}{r['score']:>6}  {r['tier']:<5} "
              f"{r['response_seconds'] * 1000:>7.1f}ms  {step['channel']}: {step['note']}")

    out = ROOT / "docs/demo-results.json"
    out.write_text(json.dumps(results, indent=2, default=str))
    print(f"\nSaved {len(results)} results to {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

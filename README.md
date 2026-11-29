# Real Estate Speed-to-Lead Agent (AI Lead Qualification + Instant Reply)

An open-source **AI lead qualification and follow-up automation** service for real estate agents and agencies. Every new lead gets an **instant personal reply**, a **transparent hot / warm / cold score**, an **agent alert for hot leads**, and a **ready-made follow-up plan**. Built with **Python, FastAPI and n8n**, with optional LLM-written replies.

![Demo results](docs/demo-results.png)

**Demo video:** [docs/speed-to-lead-demo.mp4](docs/speed-to-lead-demo.mp4) (40 seconds): a real run of the n8n email workflow with a sample lead. Form to inbox in under 2 seconds.

## The problem

Most agencies don't lose deals because of a lack of leads. They lose them because of **slow and inconsistent follow-up**. A buyer fills in a form while the agent is at a viewing, and by the time someone replies, the buyer has spoken to another agency.

## What this agent does

| Step | What happens |
|---|---|
| 1. Receive | A lead arrives from your website form, a property portal or an ad (via webhook or n8n). |
| 2. Score | Rules score the lead from 0 to 100 and explain every point (timeline, pre-approval, budget, ready-to-act wording, phone, referral). |
| 3. Reply | The lead gets a personal first reply straight away. With an OpenAI key, an LLM writes it; otherwise a template is used, so a reply is always sent. |
| 4. Alert | Hot leads (70+) trigger an alert to the agent through Slack or any webhook. |
| 5. Follow up | Each tier gets its own cadence: hot leads are contacted within hours, cold leads get a 60-day nurture. |

## Demo

```bash
pip install -r requirements.txt
python -m scripts.demo
```

```
Lead             Score  Tier   Reply in  Next step
------------------------------------------------------------------------
Sarah Collins       95  hot       0.2ms  call: Agent calls the lead now
James Patel         50  warm      0.1ms  email: Share 3 listings that match
Emily Nguyen        10  cold      0.1ms  email: Helpful buyer/seller guide
Mike Torres          0  cold      0.1ms  email: Helpful buyer/seller guide
Aisha Rahman        75  hot       0.1ms  call: Agent calls the lead now
```

"Reply in" is the agent's processing time in template mode. LLM replies add the model's response time (usually 1 to 3 seconds). The sample leads are fictional.

## Run the API

```bash
cp .env.example .env        # optional: add OPENAI_API_KEY and AGENT_WEBHOOK_URL
uvicorn app.main:app --reload
```

Send a lead:

```bash
curl -X POST http://localhost:8000/leads \
  -H "Content-Type: application/json" \
  -d '{"name":"Sarah Collins","email":"sarah@example.com","phone":"+1 555 0101",
       "timeline":"0-30 days","pre_approved":true,"budget":450000,
       "location":"Austin, TX","message":"Can we book a viewing this week?"}'
```

Live dashboard: `http://localhost:8000/dashboard` (leads appear as they arrive; click one to see the score reasons, the reply sent and the follow-up plan)

Interactive API docs: `http://localhost:8000/docs`

| Endpoint | Purpose |
|---|---|
| `POST /leads` | Score a lead, reply, alert and plan follow-ups |
| `GET /leads?tier=hot` | List processed leads, optionally by tier |
| `GET /dashboard` | Live dashboard |
| `GET /health` | Health check |

## n8n workflows

- `n8n/speed-to-lead-email-workflow.json` (used in the demo video): form webhook → agent API → instant reply email to the lead → hot-lead alert email to the agent. Add your own SMTP credential after importing.
- `n8n/speed-to-lead-workflow.json`: the same idea with a Slack alert.
- `demo/lead-form.html`: the sample agency enquiry form used in the video.


Import `n8n/speed-to-lead-workflow.json` into n8n. The flow is:

**Webhook (new lead) → Agent API (score and reply) → Is it hot? → Slack alert / CRM row**

Set `AGENT_URL` and `SLACK_WEBHOOK_URL` as n8n environment variables, then connect the CRM row to Google Sheets, HubSpot or your own CRM.

## Tests

```bash
python -m pytest -q   # 13 tests: scoring, follow-up plans, replies, API validation, dashboard
```

## Project structure

```
app/
  main.py       FastAPI service and agent alerts
  dashboard.py  live dashboard page
  scoring.py    transparent 0-100 lead scoring
  messages.py   instant reply (LLM with template fallback)
  followup.py   follow-up cadence per tier
  models.py     lead and result models
n8n/            importable n8n workflow
samples/        fictional sample leads
scripts/demo.py demo runner
tests/          pytest suite
```

## Customising for an agency

- Change point values and thresholds in `app/scoring.py`.
- Edit reply templates and the agency name in `app/messages.py` / `.env`.
- Change the follow-up cadence in `app/followup.py`.
- Replace the in-memory store with a database or Google Sheet for production use.

## Author

Built by **Muhammad Madni**, AI developer and automation specialist.
Portfolio: [madniautomates.com](https://madniautomates.com) · LinkedIn: [muhammad-madni-215929371](https://www.linkedin.com/in/muhammad-madni-215929371)

Need a lead follow-up system like this for your agency? Get in touch through the portfolio.

## License

MIT

# Think9 Feedback & Quality Hub

**Track 5 — Autonomous Customer Feedback & Product Quality Hub**  
POC for the Think9 AI & Intelligence Challenge.

Central intelligence layer that ingests consumer feedback across multiple brands, classifies issues, clusters cross-brand themes, and queues alerts for human approval before notifying brand/product teams.

## Quick start

```bash
cd think9-feedback-hub
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Seed + run pipeline (works offline — no API key required)
python -m src.seed
python -m src.pipeline

# Dashboard
streamlit run app.py
```

Optional LLM classification:

```bash
cp .env.example .env
# add OPENAI_API_KEY
```

Then toggle **Use OpenAI** in the sidebar and click **Re-run pipeline**.

## What's in the demo

| Piece | What it shows |
|-------|----------------|
| 5 Think9-style brands | AuraGlow, PureSip, NestWell, FitFuel, SoftPaws |
| ~40 feedback items | Reviews, support chats, social, email |
| Classify agent | Category, severity, sentiment, suggested action |
| Cluster agent | Cross-brand themes (e.g. packaging across brands) |
| Alert agent + HITL | Pending queue → Approve / Dismiss |
| Growth hooks | Feature asks → product roadmap signals |

## Repo layout

```
app.py                 Streamlit dashboard
src/
  models.py            Domain models
  seed.py              Sample multi-brand feedback
  classifier.py        Heuristic + optional OpenAI
  clusterer.py         Theme clustering
  alerter.py           Alert drafting
  pipeline.py          ingest → classify → cluster → alert
docs/
  ARCHITECTURE.md      System design for submission
  IMPLEMENTATION_PLAN.md  30-day MVP roadmap
data/
  sample_feedback.json
  processed/           Pipeline outputs
```

## Submission checklist

- [x] Problem & opportunity → see `docs/ARCHITECTURE.md`
- [x] System architecture & HITL → dashboard **Architecture** tab + docs
- [x] Working POC → `streamlit run app.py`
- [x] 30-day plan → `docs/IMPLEMENTATION_PLAN.md`
- [ ] Slide deck / Loom walkthrough (export from docs + record demo)

## Demo script (2–3 min)

1. Open Overview — show multi-brand severity mix.
2. Cross-brand themes — highlight packaging / quality spanning brands.
3. HITL queue — approve a critical alert, dismiss noise.
4. Feedback feed — search “leak” or “subscription”.
5. Close on 30-day plan: real ingest → Postgres → Slack routing.

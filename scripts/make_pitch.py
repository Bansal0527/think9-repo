"""Generate a concise submission pitch (PDF-ready markdown)."""

from pathlib import Path

CONTENT = """# Think9 AI Challenge — Track 5 Submission

## Feedback & Quality Hub
**Central consumer feedback intelligence across 30+ brands**

---

### 1. Problem & Opportunity

Marketplaces, support chats, and social channels bury quality fires and growth ideas inside brand silos.

| Bottleneck | Cost of inaction |
|------------|------------------|
| Slow quality detection | Bad batches ship longer; refunds + trust damage |
| No cross-brand view | Shared packaging/logistics vendors never renegotiated |
| Lost growth hooks | “Please launch X” dies in DMs / reviews |

**Why agentic AI:** continuous multi-source triage at portfolio scale, with humans only on release decisions.

---

### 2. System Architecture & Workflow

```
Ingest → Classify → Cluster → Alert → HITL Approve → Brand teams
```

- **Ingest Agent** — normalize brand/SKU/channel/time
- **Classify Agent** — category, severity, sentiment, action
- **Cluster Agent** — portfolio themes; flag cross-brand patterns
- **Alert Agent** — draft critical + cross-brand alerts
- **HITL checkpoint** — approve/dismiss before any notification

---

### 3. Proof of Concept

Working demo: `streamlit run app.py`

- 5 brands (skincare, beverage, home, nutrition, pet)
- ~40 multi-channel feedback items
- Offline heuristic classifier (+ optional OpenAI)
- Cross-brand theme detection
- Live HITL alert queue

Repo: `think9-feedback-hub`

---

### 4. Implementation Plan (30 days)

| Week | Outcome |
|------|---------|
| 1 | Postgres + 2 live connectors + eval set (≥80% accuracy) |
| 2 | Embedding clusters + Slack stub + first real cross-brand insight |
| 3 | HITL UI + approve→Slack/Linear + audit trail |
| 4 | Social/email ingest + auto-escalation + 5→15 brand plan |

**Stack:** Python · LangGraph/Temporal · Postgres/pgvector · Next.js · Slack

---

### Demo talking points (2 min)

1. Overview — severity mix across brands  
2. Themes — packaging/quality spanning brands  
3. HITL — approve a critical alert  
4. Close — 30-day path to live connectors  

---

*Built for Think9 AI & Intelligence Challenge · Track 5*
"""

if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "docs" / "SUBMISSION_PITCH.md"
    out.write_text(CONTENT.strip() + "\n", encoding="utf-8")
    print(f"Wrote {out}")

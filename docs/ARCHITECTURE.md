# Architecture — Think9 Feedback & Quality Hub

## Problem & opportunity

Think9 runs **30+ consumer brands** in parallel. Feedback today is trapped in marketplace reviews, support inboxes, and social threads — **per brand, per channel**. That creates three bottlenecks:

1. **Quality fires are slow to see** — a leaky seal or bad batch is spotted brand-by-brand, not as a portfolio pattern.
2. **Shared vendors are under-leveraged** — packaging and logistics failures that span brands never trigger a central renegotiation.
3. **Growth hooks die in DMs** — “please launch X” requests never reach a portfolio roadmap.

An agentic central hub is required because the work is continuous, multi-source, and cross-brand — humans cannot triage at portfolio scale in real time.

## System architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     SOURCE CONNECTORS                        │
│  Marketplace reviews · Gorgias/Freshdesk · Meta/X · Email   │
└───────────────────────────┬─────────────────────────────────┘
                            ▼
┌─────────────────────────────────────────────────────────────┐
│  INGEST AGENT                                                │
│  Normalize brand, SKU, channel, language, timestamp          │
│  Dedupe · PII scrub · attach region (IN focus)               │
└───────────────────────────┬─────────────────────────────────┘
                            ▼
┌─────────────────────────────────────────────────────────────┐
│  CLASSIFY AGENT                                              │
│  category · severity · sentiment · summary · action          │
│  POC: heuristic rules (+ optional LLM)                       │
│  Prod: fine-tuned classifier + LLM reasoning for edge cases  │
└───────────────────────────┬─────────────────────────────────┘
                            ▼
┌─────────────────────────────────────────────────────────────┐
│  CLUSTER AGENT                                               │
│  Theme by category (+ embeddings in prod)                    │
│  Flag cross-brand clusters · severity peak · insight text    │
└───────────────────────────┬─────────────────────────────────┘
                            ▼
┌─────────────────────────────────────────────────────────────┐
│  ALERT AGENT                                                 │
│  Draft critical/high item alerts + cross-brand theme alerts  │
│  Route suggested owners (Quality, Packaging, Brand, CX…)     │
└───────────────────────────┬─────────────────────────────────┘
                            ▼
┌─────────────────────────────────────────────────────────────┐
│  HUMAN-IN-THE-LOOP QUEUE  ← mandatory checkpoint             │
│  Approve → notify brand/product · Dismiss → train feedback   │
└───────────────────────────┬─────────────────────────────────┘
                            ▼
              Slack / Email / Linear / Brand dashboards
```

## Agent logic (POC)

| Agent | Input | Output | Autonomy |
|-------|-------|--------|----------|
| Ingest | Raw JSON / CSV | `RawFeedback` | Full (deterministic) |
| Classify | Raw text | `ClassifiedFeedback` | Full, with eval sampling |
| Cluster | Classified set | `ThemeCluster[]` | Full |
| Alert | Themes + items | `Alert[]` status=`pending` | Draft only |
| HITL | Pending alerts | `approved` / `dismissed` | **Human required** |

## Data model (simplified)

- **RawFeedback** — brand, sku, channel, text, rating, timestamp
- **ClassifiedFeedback** — + category, severity, sentiment, action, growth_hook
- **ThemeCluster** — label, brands_affected, cross_brand, insight
- **Alert** — severity, owners, status (pending → approved/dismissed)

## Human-in-the-loop checkpoints

1. **Alert release** — nothing notifies a brand team until approved.
2. **Severity overrides** — ops can dismiss false positives (feeds future training).
3. **Growth-hook promotion** — product leads accept roadmap candidates weekly.

## Security & trust

- PII scrubbing at ingest (emails, phones).
- Brand data isolation in UI filters; central themes are aggregated.
- Audit log of HITL decisions (prod).

## Why this fits Think9

It is a **centralized intelligence layer**: one pipeline, many brands, shared playbooks. Speed comes from automatic triage + cross-brand pattern detection — not from replacing brand managers.

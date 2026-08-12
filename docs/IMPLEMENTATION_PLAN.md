# 30-day implementation plan (MVP at Think9)

## Goal

Ship a production-usable MVP that ingests live feedback for **5 pilot brands**, classifies with measurable quality, and routes approved alerts to brand owners in Slack.

## Tech stack

| Layer | Choice | Why |
|-------|--------|-----|
| Language | Python 3.11+ | Fast iteration for agents + data |
| Orchestration | LangGraph or Temporal | Durable multi-agent workflows |
| LLM | OpenAI / Claude + small classifier | Cost control + quality |
| Store | Postgres + pgvector | Structured + semantic search |
| Ingest | Connector workers (APIs + mailbox) | Real channels |
| App | Next.js internal tool | Auth, roles, HITL UX |
| Notify | Slack + Linear | Where teams already work |
| Observability | LangSmith / OpenTelemetry | Eval + latency |

## Roadmap

### Days 1–7 — Foundations
- Confirm pilot brands + owner map (who gets which alert).
- Stand up Postgres schema (`feedback`, `classifications`, `themes`, `alerts`, `hitl_events`).
- Productionize ingest for 2 channels (e.g. Amazon reviews export + support helpdesk API).
- Port POC classifier; build a **200-item labeled eval set**.
- Target: ≥80% category accuracy on eval; Slack webhook stub.

### Days 8–14 — Intelligence
- Add embedding-based clustering (replace category-only buckets).
- Cross-brand theme job (nightly + near-real-time for critical).
- Severity calibration with Quality lead (critical vs high definitions).
- Growth-hook detector → weekly Product digest.
- Target: first real cross-brand packaging/QC insight surfaced.

### Days 15–21 — HITL product
- Internal UI: queue, filters, brand scope, audit trail.
- Approve → Slack message to brand channel + optional Linear ticket.
- Dismiss → reason codes (false positive, duplicate, already fixed).
- Role-based access (central ops vs brand viewers).
- Target: ops team runs daily triage without engineers.

### Days 22–30 — Scale & harden
- Add social + email connectors.
- Auto-escalation rules (e.g. ≥5 critical in 24h on one SKU).
- Cost/latency dashboards; fallback when LLM is down (heuristic path kept).
- Runbook + training for brand managers.
- Retro with Think9 leadership: expand from 5 → 15 brands.

## Success metrics

| Metric | 30-day target |
|--------|----------------|
| Time-to-alert (critical) | < 1 hour from ingest |
| HITL approve latency | < 4 business hours |
| False-positive rate (dismiss/approve) | < 25% |
| Cross-brand themes / week | ≥ 3 actionable |
| Pilot brand coverage | 5 brands, ≥2 channels each |

## Team (lean)

- 1 AI/backend engineer
- 1 full-stack (HITL UI)
- 0.5 ops/quality partner (labels + severity rules)
- Brand owners as HITL approvers (part-time)

## Risks & mitigations

| Risk | Mitigation |
|------|------------|
| Noisy marketplace text | Brand+SKU dictionaries; human dismiss loop |
| LLM cost spike | Cascade: rules → small model → LLM |
| Brand politics on central visibility | Aggregated themes first; raw PII limited |
| Connector API fragility | CSV/email fallback ingest |

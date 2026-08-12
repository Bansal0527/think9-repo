"""Feedback classification — LLM when available, heuristic fallback otherwise."""

from __future__ import annotations

import json
import os
import re
from typing import Optional

from dotenv import load_dotenv

from src.models import (
    ClassifiedFeedback,
    FeedbackChannel,
    IssueCategory,
    RawFeedback,
    Severity,
)

load_dotenv()

CATEGORY_KEYWORDS: dict[IssueCategory, list[str]] = {
    IssueCategory.QUALITY_DEFECT: [
        "leak",
        "leaked",
        "broken",
        "cracked",
        "diluted",
        "clumpy",
        "residue",
        "dissolve",
        "metallic",
        "spoiled",
        "vomit",
        "batch",
        "qc",
        "defective",
        "clogged",
        "separated",
        "off",
        "weird",
        "unsafe",
        "seal was",
        "open when",
    ],
    IssueCategory.PACKAGING: [
        "packaging",
        "seal",
        "pouch",
        "carton",
        "box",
        "nozzle",
        "zip",
        "cushioning",
        "child",
        "protective",
    ],
    IssueCategory.SHIPPING_FULFILLMENT: [
        "delivery",
        "courier",
        "shipping",
        "flipkart",
        "amazon",
        "logistics",
        "took",
        "days",
        "parcel",
        "left in sun",
    ],
    IssueCategory.FORMULA_TASTE: [
        "taste",
        "flavour",
        "flavor",
        "texture",
        "sticky",
        "aftertaste",
        "scent",
        "smell",
        "formula",
        "recipe",
        "watery",
    ],
    IssueCategory.INGREDIENTS_SAFETY: [
        "ingredient",
        "fragrance",
        "breakout",
        "chemical",
        "safety",
        "allergy",
        "sensitive",
        "vomit",
    ],
    IssueCategory.PRICING: [
        "price",
        "priced",
        "cost",
        "expensive",
        "jumped",
        "unfair",
    ],
    IssueCategory.SUPPORT_EXPERIENCE: [
        "agent",
        "support",
        "reply",
        "whatsapp",
        "waiting",
        "refund",
        "replacement",
    ],
    IssueCategory.GROWTH_HOOK: [
        "please launch",
        "please make",
        "please add",
        "please offer",
        "please sell",
        "subscription",
        "trial pack",
        "tinted",
        "unscented",
        "unflavoured",
        "refill",
        "sachet",
        "would buy",
        "would pay",
        "hint hint",
    ],
    IssueCategory.PRAISE: [
        "best",
        "love",
        "rebuy",
        "repurchase",
        "great",
        "amazing",
        "improved",
        "buying for",
    ],
}

SEVERITY_CRITICAL = [
    "vomit",
    "unsafe",
    "chemical",
    "spoiled",
    "breakout",
    "ruined",
    "child safety",
    "safety concern",
]
SEVERITY_HIGH = [
    "leak",
    "cracked",
    "seal was already open",
    "refund",
    "batch",
    "diluted",
    "didn't dissolve",
    "not dissolve",
]


def _score_keywords(text: str, keywords: list[str]) -> int:
    lower = text.lower()
    return sum(1 for kw in keywords if kw in lower)


def _heuristic_classify(item: RawFeedback) -> ClassifiedFeedback:
    text = item.text
    scores = {
        cat: _score_keywords(text, kws) for cat, kws in CATEGORY_KEYWORDS.items()
    }

    # Rating bias
    if item.rating is not None:
        if item.rating <= 2:
            scores[IssueCategory.QUALITY_DEFECT] += 1
        elif item.rating >= 5:
            scores[IssueCategory.PRAISE] += 1

    category = max(scores, key=scores.get)
    if scores[category] == 0:
        category = IssueCategory.OTHER

    lower = text.lower()
    is_growth = category == IssueCategory.GROWTH_HOOK or scores[IssueCategory.GROWTH_HOOK] > 0

    if any(k in lower for k in SEVERITY_CRITICAL):
        severity = Severity.CRITICAL
    elif any(k in lower for k in SEVERITY_HIGH) or (item.rating is not None and item.rating <= 2):
        severity = Severity.HIGH
    elif category in {IssueCategory.PRAISE, IssueCategory.GROWTH_HOOK}:
        severity = Severity.POSITIVE if category == IssueCategory.PRAISE else Severity.LOW
    elif item.rating is not None and item.rating <= 3:
        severity = Severity.MEDIUM
    else:
        severity = Severity.LOW

    if category == IssueCategory.PRAISE:
        severity = Severity.POSITIVE
        sentiment = 0.85
    elif category == IssueCategory.GROWTH_HOOK:
        sentiment = 0.55
    elif severity in {Severity.CRITICAL, Severity.HIGH}:
        sentiment = -0.8 if severity == Severity.CRITICAL else -0.55
    elif severity == Severity.MEDIUM:
        sentiment = -0.25
    else:
        sentiment = 0.1

    action_map = {
        IssueCategory.QUALITY_DEFECT: "Escalate to Quality / Manufacturing for batch review",
        IssueCategory.PACKAGING: "Notify Packaging Design + 3PL for protective pack audit",
        IssueCategory.SHIPPING_FULFILLMENT: "Flag to Logistics ops; check SLA vs carrier",
        IssueCategory.FORMULA_TASTE: "Route to Product R&D for sensory / formula check",
        IssueCategory.INGREDIENTS_SAFETY: "Immediate Product Safety review; pause claim if needed",
        IssueCategory.PRICING: "Share with Brand + Pricing for loyalty retention offer",
        IssueCategory.SUPPORT_EXPERIENCE: "Coach support SLA; open recovery ticket",
        IssueCategory.GROWTH_HOOK: "Log as product opportunity for brand roadmap",
        IssueCategory.PRAISE: "Amplify as UGC / social proof candidate",
        IssueCategory.OTHER: "Manual triage by brand ops",
    }

    tags = [category.value]
    if is_growth and category != IssueCategory.GROWTH_HOOK:
        tags.append("growth_signal")
    if item.channel == FeedbackChannel.SOCIAL:
        tags.append("public")

    summary = re.sub(r"\s+", " ", text).strip()
    if len(summary) > 140:
        summary = summary[:137] + "..."

    return ClassifiedFeedback(
        feedback_id=item.id,
        brand=item.brand,
        sku=item.sku,
        channel=item.channel,
        text=item.text,
        rating=item.rating,
        created_at=item.created_at,
        category=category if not (is_growth and category == IssueCategory.PRAISE) else (
            IssueCategory.GROWTH_HOOK if is_growth and "please" in lower else category
        ),
        severity=severity,
        sentiment=sentiment,
        summary=summary,
        suggested_action=action_map.get(category, action_map[IssueCategory.OTHER]),
        is_growth_hook=is_growth or category == IssueCategory.GROWTH_HOOK,
        tags=tags,
        classifier="heuristic",
    )


def _llm_classify(item: RawFeedback, client) -> Optional[ClassifiedFeedback]:
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    schema_hint = {
        "category": [c.value for c in IssueCategory],
        "severity": [s.value for s in Severity],
        "sentiment": "float -1..1",
        "summary": "max 20 words",
        "suggested_action": "one sentence",
        "is_growth_hook": "bool",
        "tags": ["string"],
    }
    prompt = f"""Classify this consumer feedback for an Indian multi-brand CPG company.
Return ONLY valid JSON matching keys: {json.dumps(schema_hint)}

Brand: {item.brand}
SKU: {item.sku}
Channel: {item.channel.value}
Rating: {item.rating}
Text: {item.text}
"""
    try:
        resp = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "You are a product quality intelligence analyst. Output JSON only."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.1,
            response_format={"type": "json_object"},
        )
        data = json.loads(resp.choices[0].message.content)
        category = IssueCategory(data.get("category", "other"))
        severity = Severity(data.get("severity", "medium"))
        return ClassifiedFeedback(
            feedback_id=item.id,
            brand=item.brand,
            sku=item.sku,
            channel=item.channel,
            text=item.text,
            rating=item.rating,
            created_at=item.created_at,
            category=category,
            severity=severity,
            sentiment=float(data.get("sentiment", 0)),
            summary=str(data.get("summary", item.text[:120])),
            suggested_action=str(data.get("suggested_action", "Manual triage")),
            is_growth_hook=bool(data.get("is_growth_hook", False)),
            tags=list(data.get("tags", [])),
            classifier="openai",
        )
    except Exception:
        return None


def classify_feedback(items: list[RawFeedback], use_llm: bool = True) -> list[ClassifiedFeedback]:
    client = None
    if use_llm and os.getenv("OPENAI_API_KEY"):
        try:
            from openai import OpenAI

            client = OpenAI()
        except Exception:
            client = None

    results: list[ClassifiedFeedback] = []
    for item in items:
        classified = None
        if client is not None:
            classified = _llm_classify(item, client)
        if classified is None:
            classified = _heuristic_classify(item)
        # Prefer growth_hook category when clearly a feature ask
        if classified.is_growth_hook and classified.category in {
            IssueCategory.PRAISE,
            IssueCategory.OTHER,
            IssueCategory.FORMULA_TASTE,
        }:
            lower = item.text.lower()
            if any(k in lower for k in CATEGORY_KEYWORDS[IssueCategory.GROWTH_HOOK]):
                classified.category = IssueCategory.GROWTH_HOOK
                classified.severity = Severity.LOW
                classified.suggested_action = (
                    "Log as product opportunity for brand roadmap"
                )
        results.append(classified)
    return results

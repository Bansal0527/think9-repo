"""Cluster classified feedback into cross-brand themes."""

from __future__ import annotations

from collections import defaultdict

from src.models import ClassifiedFeedback, IssueCategory, Severity, ThemeCluster

SEVERITY_RANK = {
    Severity.POSITIVE: 0,
    Severity.LOW: 1,
    Severity.MEDIUM: 2,
    Severity.HIGH: 3,
    Severity.CRITICAL: 4,
}


THEME_LABELS: dict[IssueCategory, str] = {
    IssueCategory.QUALITY_DEFECT: "Product quality / batch defects",
    IssueCategory.PACKAGING: "Packaging integrity & protective design",
    IssueCategory.SHIPPING_FULFILLMENT: "Delivery SLA & last-mile damage",
    IssueCategory.FORMULA_TASTE: "Formula, taste & sensory issues",
    IssueCategory.INGREDIENTS_SAFETY: "Ingredients & safety concerns",
    IssueCategory.PRICING: "Pricing & perceived value",
    IssueCategory.SUPPORT_EXPERIENCE: "Support SLA & recovery gaps",
    IssueCategory.GROWTH_HOOK: "Product roadmap / growth hooks",
    IssueCategory.PRAISE: "Advocacy & social proof",
    IssueCategory.OTHER: "Uncategorized signals",
}


def cluster_themes(items: list[ClassifiedFeedback]) -> list[ThemeCluster]:
    buckets: dict[IssueCategory, list[ClassifiedFeedback]] = defaultdict(list)
    for item in items:
        buckets[item.category].append(item)

    themes: list[ThemeCluster] = []
    for idx, (category, group) in enumerate(sorted(buckets.items(), key=lambda x: -len(x[1])), start=1):
        brands = sorted({g.brand for g in group})
        peak = max(group, key=lambda g: SEVERITY_RANK[g.severity]).severity
        avg_sent = sum(g.sentiment for g in group) / max(len(group), 1)
        cross = len(brands) >= 2

        if category == IssueCategory.GROWTH_HOOK:
            insight = (
                f"{len(group)} consumers across {len(brands)} brand(s) requested adjacent SKUs "
                f"or formats — prioritize for portfolio roadmap."
            )
        elif category == IssueCategory.QUALITY_DEFECT and peak in {Severity.CRITICAL, Severity.HIGH}:
            insight = (
                f"Elevated quality signal across {', '.join(brands)}. "
                f"Recommend batch hold + shared QC playbook review."
            )
        elif cross and category == IssueCategory.PACKAGING:
            insight = (
                "Packaging failures span multiple brands — candidate for central packaging "
                "vendor renegotiation and shared protective-pack standard."
            )
        elif category == IssueCategory.PRAISE:
            insight = (
                f"Strong advocacy on {', '.join(brands)} — mine for UGC and paid social creative."
            )
        else:
            insight = (
                f"{len(group)} items tagged {category.value} "
                f"({'cross-brand' if cross else 'single-brand'})."
            )

        themes.append(
            ThemeCluster(
                theme_id=f"theme-{idx:02d}",
                label=THEME_LABELS.get(category, category.value),
                category=category,
                brands_affected=brands,
                feedback_ids=[g.feedback_id for g in group],
                count=len(group),
                avg_sentiment=round(avg_sent, 3),
                cross_brand=cross,
                severity_peak=peak,
                insight=insight,
            )
        )
    return themes

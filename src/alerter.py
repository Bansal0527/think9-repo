"""Alert generation with human-in-the-loop pending status."""

from __future__ import annotations

from src.models import (
    Alert,
    AlertStatus,
    ClassifiedFeedback,
    Severity,
    ThemeCluster,
)

OWNER_MAP = {
    "quality_defect": ["Quality", "Manufacturing"],
    "packaging": ["Packaging", "Supply Chain"],
    "shipping_fulfillment": ["Logistics", "Brand Ops"],
    "formula_taste": ["R&D", "Brand"],
    "ingredients_safety": ["Product Safety", "Legal"],
    "pricing": ["Brand", "Finance"],
    "support_experience": ["CX", "Brand Ops"],
    "growth_hook": ["Brand", "Product"],
    "praise": ["Marketing", "Brand"],
    "other": ["Brand Ops"],
}


def generate_alerts(
    classified: list[ClassifiedFeedback],
    themes: list[ThemeCluster],
) -> list[Alert]:
    alerts: list[Alert] = []
    alert_n = 0

    # 1) Critical / high individual items
    for item in classified:
        if item.severity not in {Severity.CRITICAL, Severity.HIGH}:
            continue
        if item.category.value in {"praise", "growth_hook"}:
            continue
        alert_n += 1
        alerts.append(
            Alert(
                alert_id=f"alert-{alert_n:03d}",
                title=f"[{item.severity.value.upper()}] {item.brand} · {item.sku}",
                reason=item.summary,
                severity=item.severity,
                brands=[item.brand],
                feedback_ids=[item.feedback_id],
                recommended_owners=OWNER_MAP.get(item.category.value, ["Brand Ops"]),
                status=AlertStatus.PENDING,
            )
        )

    # 2) Cross-brand theme alerts (volume bundling of insights)
    for theme in themes:
        if not theme.cross_brand:
            continue
        if theme.category.value in {"praise"}:
            continue
        if theme.count < 2:
            continue
        # Skip if severity is only positive/low unless growth hook
        if theme.severity_peak in {Severity.POSITIVE} and theme.category.value != "growth_hook":
            continue
        alert_n += 1
        sev = theme.severity_peak if theme.category.value != "growth_hook" else Severity.LOW
        alerts.append(
            Alert(
                alert_id=f"alert-{alert_n:03d}",
                title=f"[CROSS-BRAND] {theme.label}",
                reason=theme.insight,
                severity=sev,
                brands=theme.brands_affected,
                feedback_ids=theme.feedback_ids,
                theme_id=theme.theme_id,
                recommended_owners=OWNER_MAP.get(theme.category.value, ["Brand Ops"]),
                status=AlertStatus.PENDING,
            )
        )

    # Deduplicate by title+brands roughly — keep order
    seen: set[str] = set()
    unique: list[Alert] = []
    for a in alerts:
        key = f"{a.title}|{','.join(a.brands)}"
        if key in seen:
            continue
        seen.add(key)
        unique.append(a)
    return unique

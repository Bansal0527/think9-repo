"""Domain models for the Think9 Feedback & Quality Hub."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class FeedbackChannel(str, Enum):
    REVIEW = "review"
    SUPPORT_CHAT = "support_chat"
    SOCIAL = "social"
    EMAIL = "email"


class Severity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    POSITIVE = "positive"


class IssueCategory(str, Enum):
    QUALITY_DEFECT = "quality_defect"
    PACKAGING = "packaging"
    SHIPPING_FULFILLMENT = "shipping_fulfillment"
    FORMULA_TASTE = "formula_taste"
    INGREDIENTS_SAFETY = "ingredients_safety"
    PRICING = "pricing"
    SUPPORT_EXPERIENCE = "support_experience"
    GROWTH_HOOK = "growth_hook"
    PRAISE = "praise"
    OTHER = "other"


class AlertStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    DISMISSED = "dismissed"
    SENT = "sent"


class RawFeedback(BaseModel):
    id: str
    brand: str
    sku: str
    channel: FeedbackChannel
    text: str
    rating: Optional[float] = None
    created_at: datetime
    region: str = "IN"
    language: str = "en"


class ClassifiedFeedback(BaseModel):
    feedback_id: str
    brand: str
    sku: str
    channel: FeedbackChannel
    text: str
    rating: Optional[float] = None
    created_at: datetime
    category: IssueCategory
    severity: Severity
    sentiment: float = Field(ge=-1.0, le=1.0)
    summary: str
    suggested_action: str
    is_growth_hook: bool = False
    tags: list[str] = Field(default_factory=list)
    classifier: str = "heuristic"


class ThemeCluster(BaseModel):
    theme_id: str
    label: str
    category: IssueCategory
    brands_affected: list[str]
    feedback_ids: list[str]
    count: int
    avg_sentiment: float
    cross_brand: bool
    severity_peak: Severity
    insight: str


class Alert(BaseModel):
    alert_id: str
    title: str
    reason: str
    severity: Severity
    brands: list[str]
    feedback_ids: list[str]
    theme_id: Optional[str] = None
    status: AlertStatus = AlertStatus.PENDING
    recommended_owners: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)

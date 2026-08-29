"""Structured compliance review output."""

from __future__ import annotations

from pydantic import BaseModel, Field


class ComplianceReview(BaseModel):
    question: str
    verdict: str
    citations: list[str] = Field(default_factory=list)
    reason: str = ""
    plan_facts_source: str = "vlm"
    retrieved_clauses: list[str] = Field(default_factory=list)
    entities: list[dict] = Field(default_factory=list)
    missing_measurements: list[dict] = Field(default_factory=list)
    confidence: float = Field(
        ge=0.0,
        le=1.0,
        description="1.0 when facts and code are complete; lower when measurements missing.",
    )
    raw_model: str = ""

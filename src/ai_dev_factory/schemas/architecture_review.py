from enum import Enum

from pydantic import BaseModel, Field


class ReviewSeverity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class ReviewFinding(BaseModel):
    title: str
    description: str
    severity: ReviewSeverity

    related_requirement_ids: list[str] = Field(
        default_factory=list
    )

    recommendation: str


class ArchitectureReview(BaseModel):
    overall_assessment: str

    findings: list[ReviewFinding] = Field(
        default_factory=list
    )

    strengths: list[str] = Field(
        default_factory=list
    )

    missing_components: list[str] = Field(
        default_factory=list
    )

    approval_recommendation: str = Field(
        description="APPROVE, REVISE, or REJECT"
    )
from enum import Enum
from pydantic import BaseModel, Field


class SemanticIssueType(str, Enum):
    CONTRADICTION = "contradiction"
    MISSING_DEPENDENCY = "missing_dependency"
    UNCLEAR_REQUIREMENT = "unclear_requirement"
    MISSING_BUSINESS_RULE = "missing_business_rule"
    DESIGN_RISK = "design_risk"


class SemanticIssue(BaseModel):
    issue_type: SemanticIssueType

    related_requirement_ids: list[str] = Field(
        default_factory=list
    )

    explanation: str

    impact: str

    clarification_question: str | None = None


class SemanticValidationResult(BaseModel):
    has_issues: bool

    issues: list[SemanticIssue] = Field(
        default_factory=list
    )

    overall_assessment: str
from enum import Enum
from pydantic import BaseModel, Field


class IssueSeverity(str, Enum):
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


class ValidationIssue(BaseModel):
    code: str
    severity: IssueSeverity
    message: str
    related_requirement_id: str | None = None


class ValidationReport(BaseModel):
    is_valid: bool
    total_issues: int
    errors: list[ValidationIssue] = Field(default_factory=list)
    warnings: list[ValidationIssue] = Field(default_factory=list)
    information: list[ValidationIssue] = Field(default_factory=list)
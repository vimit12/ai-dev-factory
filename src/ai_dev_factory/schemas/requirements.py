from enum import Enum
from pydantic import BaseModel, Field


class Priority(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class FunctionalRequirement(BaseModel):
    id: str = Field(description="Unique requirement ID, e.g. FR-001")
    description: str
    priority: Priority
    acceptance_criteria: list[str] = Field(default_factory=list)
    source_section: str | None = None


class NonFunctionalRequirement(BaseModel):
    id: str = Field(description="Unique requirement ID, e.g. NFR-001")
    description: str
    priority: Priority
    acceptance_criteria: list[str] = Field(default_factory=list)
    source_section: str | None = None


class BusinessRule(BaseModel):
    id: str
    description: str


class Ambiguity(BaseModel):
    question: str
    related_requirement_id: str | None = None
    impact: str


class RequirementAnalysis(BaseModel):
    project_name: str

    functional_requirements: list[FunctionalRequirement] = Field(
        default_factory=list
    )

    non_functional_requirements: list[NonFunctionalRequirement] = Field(
        default_factory=list
    )

    business_rules: list[BusinessRule] = Field(
        default_factory=list
    )

    ambiguities: list[Ambiguity] = Field(
        default_factory=list
    )
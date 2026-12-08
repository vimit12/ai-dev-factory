from pydantic import BaseModel, Field


class ArchitectureComponent(BaseModel):
    name: str
    responsibility: str
    technology: str
    related_requirement_ids: list[str] = Field(default_factory=list)


class DatabaseEntity(BaseModel):
    name: str
    description: str
    fields: list[str] = Field(default_factory=list)


class APIEndpoint(BaseModel):
    method: str
    path: str
    description: str
    authentication_required: bool = True
    related_requirement_ids: list[str] = Field(default_factory=list)


class AWSIntegration(BaseModel):
    service: str
    purpose: str
    operations: list[str] = Field(default_factory=list)
    security_considerations: list[str] = Field(default_factory=list)


class ArchitectureDecision(BaseModel):
    decision: str
    rationale: str
    alternatives: list[str] = Field(default_factory=list)


class ArchitectureRisk(BaseModel):
    risk: str
    impact: str
    mitigation: str


class SoftwareArchitecture(BaseModel):
    project_name: str
    architecture_overview: str
    components: list[ArchitectureComponent] = Field(
        default_factory=list
    )
    database_entities: list[DatabaseEntity] = Field(
        default_factory=list
    )
    api_endpoints: list[APIEndpoint] = Field(
        default_factory=list
    )
    aws_integrations: list[AWSIntegration] = Field(
        default_factory=list
    )
    architecture_decisions: list[ArchitectureDecision] = Field(
        default_factory=list
    )
    risks: list[ArchitectureRisk] = Field(
        default_factory=list
    )
    assumptions: list[str] = Field(default_factory=list)
    unresolved_questions: list[str] = Field(default_factory=list)
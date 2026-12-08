from enum import Enum

from pydantic import BaseModel, Field


class TaskType(str, Enum):
    SETUP = "setup"
    DATABASE = "database"
    BACKEND = "backend"
    AWS_INTEGRATION = "aws_integration"
    SECURITY = "security"
    TESTING = "testing"
    DOCUMENTATION = "documentation"


class ImplementationTask(BaseModel):
    task_id: str

    title: str

    description: str

    task_type: TaskType

    related_requirement_ids: list[str] = Field(
        default_factory=list
    )

    dependencies: list[str] = Field(
        default_factory=list
    )

    files_to_create: list[str] = Field(
        default_factory=list
    )

    files_to_modify: list[str] = Field(
        default_factory=list
    )

    acceptance_criteria: list[str] = Field(
        default_factory=list
    )

    implementation_notes: list[str] = Field(
        default_factory=list
    )


class ImplementationPlan(BaseModel):
    project_name: str

    summary: str

    tasks: list[ImplementationTask] = Field(
        default_factory=list
    )

    execution_order: list[str] = Field(
        default_factory=list
    )

    assumptions: list[str] = Field(
        default_factory=list
    )
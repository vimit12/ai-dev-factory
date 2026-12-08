"""Tests for implementation plan validation including business rule traceability."""

from ai_dev_factory.chains.plan_validation import validate_implementation_plan
from ai_dev_factory.schemas.implementation_plan import (
    ImplementationPlan,
    ImplementationTask,
    TaskType,
)
from ai_dev_factory.schemas.requirements import (
    BusinessRule,
    FunctionalRequirement,
    Priority,
    RequirementAnalysis,
)


def test_plan_validation_accepts_business_rule_references() -> None:
    analysis = RequirementAnalysis(
        project_name="S3 Provisioner",
        functional_requirements=[
            FunctionalRequirement(
                id="FR-001",
                description="Create bucket testbucket123.",
                priority=Priority.HIGH,
            )
        ],
        business_rules=[
            BusinessRule(
                id="BR-001",
                description="Cancel if bucket already exists.",
            )
        ],
    )
    plan = ImplementationPlan(
        project_name="S3 Provisioner",
        summary="Create S3 provisioner CLI.",
        tasks=[
            ImplementationTask(
                task_id="T001",
                title="Implement S3 provisioner",
                description="Implement HeadBucket and CreateBucket.",
                task_type=TaskType.BACKEND,
                related_requirement_ids=["FR-001", "BR-001"],
                files_to_create=["provision_s3.py"],
            )
        ],
        execution_order=["T001"],
    )

    issues = validate_implementation_plan(plan, analysis)
    assert issues == []


def test_plan_validation_flags_unknown_requirement_id() -> None:
    analysis = RequirementAnalysis(project_name="S3 Provisioner")
    plan = ImplementationPlan(
        project_name="S3 Provisioner",
        summary="Summary",
        tasks=[
            ImplementationTask(
                task_id="T001",
                title="Task",
                description="Desc",
                task_type=TaskType.BACKEND,
                related_requirement_ids=["BR-999"],
            )
        ],
        execution_order=["T001"],
    )

    issues = validate_implementation_plan(plan, analysis)
    assert issues == ["T001 references invalid requirement BR-999"]

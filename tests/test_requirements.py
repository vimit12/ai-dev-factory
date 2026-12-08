import pytest

from pydantic import ValidationError

from ai_dev_factory.schemas.requirements import (
    RequirementAnalysis,
    FunctionalRequirement,
    Priority
)


def test_valid_requirement():

    requirement = FunctionalRequirement(
        id="FR-001",
        description="Employee can apply for leave",
        priority=Priority.HIGH
    )

    assert requirement.id == "FR-001"
    assert requirement.priority == Priority.HIGH


def test_invalid_priority():

    with pytest.raises(ValidationError):

        FunctionalRequirement(
            id="FR-001",
            description="Employee can apply for leave",
            priority="URGENT"
        )


def test_empty_requirement_analysis():

    result = RequirementAnalysis(project_name="Test Project")

    assert result.project_name == "Test Project"
    assert result.functional_requirements == []
    assert result.non_functional_requirements == []
    assert result.business_rules == []
    assert result.ambiguities == []
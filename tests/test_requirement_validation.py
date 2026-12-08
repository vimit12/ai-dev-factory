from ai_dev_factory.chains.requirement_validation import (
    validate_requirement_analysis,
)

from ai_dev_factory.schemas.requirements import (
    RequirementAnalysis,
    FunctionalRequirement,
    NonFunctionalRequirement,
    BusinessRule,
    Ambiguity,
    Priority,
)


def test_valid_requirement():

    analysis = RequirementAnalysis(
        project_name="Cloud Resource Manager",
        functional_requirements=[
            FunctionalRequirement(
                id="FR-001",
                description="Users can create EC2 instances.",
                priority=Priority.HIGH,
                acceptance_criteria=[
                    "Authenticated users can create EC2 instances."
                ],
                source_section="EC2 Management",
            )
        ],
    )

    report = validate_requirement_analysis(analysis)

    assert report.is_valid is True
    assert report.total_issues == 0


def test_duplicate_requirement_ids():

    analysis = RequirementAnalysis(
        project_name="Cloud Resource Manager",
        functional_requirements=[
            FunctionalRequirement(
                id="FR-001",
                description="Create EC2 instance.",
                priority=Priority.HIGH,
                acceptance_criteria=["Instance is created."],
            ),
            FunctionalRequirement(
                id="FR-001",
                description="Create S3 bucket.",
                priority=Priority.HIGH,
                acceptance_criteria=["Bucket is created."],
            ),
        ],
    )

    report = validate_requirement_analysis(analysis)

    assert report.is_valid is False
    assert any(
        issue.code == "DUPLICATE_REQUIREMENT_ID"
        for issue in report.errors
    )


def test_missing_acceptance_criteria():

    analysis = RequirementAnalysis(
        project_name="Cloud Resource Manager",
        functional_requirements=[
            FunctionalRequirement(
                id="FR-001",
                description="Users can create EC2 instances.",
                priority=Priority.HIGH,
            )
        ],
    )

    report = validate_requirement_analysis(analysis)

    assert report.is_valid is True
    assert any(
        issue.code == "MISSING_ACCEPTANCE_CRITERIA"
        for issue in report.warnings
    )


def test_invalid_ambiguity_reference():

    analysis = RequirementAnalysis(
        project_name="Cloud Resource Manager",
        ambiguities=[
            Ambiguity(
                question="Which AWS regions should be supported?",
                related_requirement_id="FR-999",
                impact="Impacts resource provisioning.",
            )
        ],
    )

    report = validate_requirement_analysis(analysis)

    assert report.is_valid is False
    assert any(
        issue.code == "INVALID_AMBIGUITY_REFERENCE"
        for issue in report.errors
    )
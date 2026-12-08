from collections import Counter

from ai_dev_factory.schemas.requirements import RequirementAnalysis
from ai_dev_factory.schemas.validation import (
    IssueSeverity,
    ValidationIssue,
    ValidationReport,
)


def validate_requirement_analysis(
    analysis: RequirementAnalysis,
) -> ValidationReport:

    errors = []
    warnings = []
    information = []

    def add_issue(
        code: str,
        severity: IssueSeverity,
        message: str,
        requirement_id: str | None = None,
    ):
        issue = ValidationIssue(
            code=code,
            severity=severity,
            message=message,
            related_requirement_id=requirement_id,
        )

        if severity == IssueSeverity.ERROR:
            errors.append(issue)

        elif severity == IssueSeverity.WARNING:
            warnings.append(issue)

        else:
            information.append(issue)

    # Collect all requirement IDs
    all_requirements = (
        analysis.functional_requirements
        + analysis.non_functional_requirements
    )

    requirement_ids = [req.id for req in all_requirements]

    # 1. Check duplicate IDs
    id_counts = Counter(requirement_ids)

    for requirement_id, count in id_counts.items():
        if count > 1:
            add_issue(
                code="DUPLICATE_REQUIREMENT_ID",
                severity=IssueSeverity.ERROR,
                message=f"Requirement ID {requirement_id} appears {count} times.",
                requirement_id=requirement_id,
            )

    # 2. Check missing acceptance criteria
    for requirement in all_requirements:
        if not requirement.acceptance_criteria:
            add_issue(
                code="MISSING_ACCEPTANCE_CRITERIA",
                severity=IssueSeverity.WARNING,
                message="Requirement has no acceptance criteria.",
                requirement_id=requirement.id,
            )

    # 3. Check missing source sections
    for requirement in all_requirements:
        if not requirement.source_section:
            add_issue(
                code="MISSING_SOURCE_SECTION",
                severity=IssueSeverity.INFO,
                message="Original source section could not be identified.",
                requirement_id=requirement.id,
            )

    # 4. Check ambiguity references
    valid_ids = set(requirement_ids)

    for ambiguity in analysis.ambiguities:
        if ambiguity.related_requirement_id:
            if ambiguity.related_requirement_id not in valid_ids:
                add_issue(
                    code="INVALID_AMBIGUITY_REFERENCE",
                    severity=IssueSeverity.ERROR,
                    message=(
                        "Ambiguity references a requirement ID "
                        "that does not exist."
                    ),
                    requirement_id=ambiguity.related_requirement_id,
                )

        add_issue(
            code="UNRESOLVED_AMBIGUITY",
            severity=IssueSeverity.WARNING,
            message=ambiguity.question,
            requirement_id=ambiguity.related_requirement_id,
        )

    # 5. Check empty business rules
    for rule in analysis.business_rules:
        if not rule.description.strip():
            add_issue(
                code="EMPTY_BUSINESS_RULE",
                severity=IssueSeverity.ERROR,
                message="Business rule has an empty description.",
                requirement_id=rule.id,
            )

    total_issues = len(errors) + len(warnings) + len(information)

    return ValidationReport(
        is_valid=len(errors) == 0,
        total_issues=total_issues,
        errors=errors,
        warnings=warnings,
        information=information,
    )
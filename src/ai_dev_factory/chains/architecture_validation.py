from ai_dev_factory.schemas.architecture import (
    SoftwareArchitecture,
)

from ai_dev_factory.schemas.requirements import (
    RequirementAnalysis,
)


def validate_architecture_traceability(
    analysis: RequirementAnalysis,
    architecture: SoftwareArchitecture,
) -> list[str]:

    valid_ids = {
        requirement.id
        for requirement in (
            analysis.functional_requirements
            + analysis.non_functional_requirements
        )
    }

    issues = []

    for component in architecture.components:
        for requirement_id in component.related_requirement_ids:

            if requirement_id not in valid_ids:
                issues.append(
                    f"Component '{component.name}' references "
                    f"unknown requirement ID: {requirement_id}"
                )

    for endpoint in architecture.api_endpoints:
        for requirement_id in endpoint.related_requirement_ids:

            if requirement_id not in valid_ids:
                issues.append(
                    f"Endpoint '{endpoint.path}' references "
                    f"unknown requirement ID: {requirement_id}"
                )

    return issues
from ai_dev_factory.chains.architecture_review import (
    architecture_review_chain,
)

from ai_dev_factory.chains.architecture_validation import (
    validate_architecture_traceability,
)


def review_architecture(
    requirement_analysis,
    architecture,
):

    # Deterministic validation
    traceability_issues = validate_architecture_traceability(
        requirement_analysis,
        architecture,
    )

    # LLM-based architecture review
    review = architecture_review_chain.invoke({
        "requirement_analysis": (
            requirement_analysis.model_dump_json(indent=2)
        ),
        "architecture": architecture.model_dump_json(indent=2),
    })

    return {
        "traceability_issues": traceability_issues,
        "architecture_review": review,
    }
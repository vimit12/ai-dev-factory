from ai_dev_factory.chains.requirement_extraction import (
    get_requirement_chain,
)
from ai_dev_factory.chains.semantic_validation import (
    get_semantic_validation_chain,
)
from ai_dev_factory.schemas.requirements import RequirementAnalysis
from ai_dev_factory.schemas.semantic_validation import (
    SemanticValidationResult,
)


def analyse_requirements(requirement_document: str) -> RequirementAnalysis:
    chain = get_requirement_chain()

    return chain.invoke({
        "requirement_document": requirement_document,
    })


def validate_semantics(
    analysis: RequirementAnalysis,
) -> SemanticValidationResult:
    chain = get_semantic_validation_chain()

    return chain.invoke({
        "requirement_analysis": analysis.model_dump_json(indent=2),
    })

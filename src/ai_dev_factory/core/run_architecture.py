from ai_dev_factory.chains.architecture_generation import (
    architecture_chain,
)


def generate_architecture(
    requirement_analysis: dict,
    clarification_responses: dict,
):

    architecture = architecture_chain.invoke({
        "requirement_analysis": requirement_analysis,
        "clarification_responses": clarification_responses,
    })

    return architecture
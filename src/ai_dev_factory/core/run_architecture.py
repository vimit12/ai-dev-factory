from ai_dev_factory.chains.architecture_generation import (
    get_architecture_chain,
)


def generate_architecture(
    requirement_analysis: dict,
    clarification_responses: dict,
    feedback: str = "",
):
    chain = get_architecture_chain()
    return chain.invoke({
        "requirement_analysis": requirement_analysis,
        "clarification_responses": clarification_responses,
        "feedback": feedback or "None",
    })

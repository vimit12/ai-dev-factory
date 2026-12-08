from langgraph.types import Command

from ai_dev_factory.core.clarification_graph import (
    clarification_graph,
)


def run_clarification(
    requirement_analysis: dict,
    semantic_validation: dict,
):

    config = {
        "configurable": {
            "thread_id": "cloud-resource-manager-001"
        }
    }

    initial_state = {
        "requirement_analysis": requirement_analysis,
        "semantic_validation": semantic_validation,
        "clarification_questions": [],
        "clarification_responses": {},
    }

    # Start workflow
    result = clarification_graph.invoke(
        initial_state,
        config=config,
    )

    # Check if workflow was interrupted
    if "__interrupt__" in result:

        interrupt_data = result["__interrupt__"][0].value

        print("\n========== CLARIFICATION REQUIRED ==========\n")

        questions = interrupt_data["questions"]

        responses = {}

        for question in questions:
            print(f"\nQuestion: {question}")
            responses[question] = input("Your answer: ")

        # Resume workflow
        result = clarification_graph.invoke(
            Command(resume=responses),
            config=config,
        )

    return result
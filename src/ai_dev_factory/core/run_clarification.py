from langgraph.types import Command

from ai_dev_factory.core.clarification_graph import (
    clarification_graph,
)

DEFAULT_ASSUMPTION_NOTE = (
    "No human answer provided; proceed with a safe, standard default assumption."
)


def run_clarification(
    requirement_analysis: dict,
    semantic_validation: dict,
    auto_assume: bool = False,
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
        questions = interrupt_data["questions"]
        responses = {}

        if auto_assume:
            for question in questions:
                responses[question] = DEFAULT_ASSUMPTION_NOTE
        else:
            print("\n========== CLARIFICATION REQUIRED ==========\n")
            print("(Press Enter on any question to let the factory choose a safe default assumption.)")
            for question in questions:
                print(f"\nQuestion: {question}")
                try:
                    answer = input("Your answer: ").strip()
                except EOFError:
                    answer = ""
                responses[question] = answer or DEFAULT_ASSUMPTION_NOTE

        # Resume workflow
        result = clarification_graph.invoke(
            Command(resume=responses),
            config=config,
        )

    return result

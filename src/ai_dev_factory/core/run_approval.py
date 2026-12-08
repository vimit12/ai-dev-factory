from langgraph.types import Command

from ai_dev_factory.core.architecture_approval import (
    architecture_approval_graph,
)


def approve_architecture(architecture, review, auto_approve: bool = False):

    config = {
        "configurable": {
            "thread_id": "cloud-resource-manager-architecture"
        }
    }

    initial_state = {
        "architecture": architecture.model_dump(),
        "architecture_review": review.model_dump(),
        "approval_status": "pending",
        "human_feedback": "",
    }

    result = architecture_approval_graph.invoke(
        initial_state,
        config=config,
    )

    if "__interrupt__" in result:

        interrupt_data = result["__interrupt__"][0].value

        if auto_approve:
            decision = "approve"
            feedback = ""
        else:
            print("\n========== ARCHITECTURE APPROVAL ==========\n")
            print("Reviewer assessment:")
            print(interrupt_data["review"]["overall_assessment"])
            print("\nReview recommendation:")
            print(interrupt_data["review"]["approval_recommendation"])
            print("\nAvailable actions: approve / revise / reject")

            try:
                decision = input("\nYour decision: ").strip().lower()
            except EOFError:
                decision = "approve"

            while decision not in ["approve", "revise", "reject"]:
                decision = input(
                    "Please enter approve, revise or reject: "
                ).strip().lower()

            feedback = ""
            if decision in ["revise", "reject"]:
                feedback = input("Provide your feedback: ")

        result = architecture_approval_graph.invoke(
            Command(
                resume={
                    "decision": decision,
                    "feedback": feedback,
                }
            ),
            config=config,
        )

    return result

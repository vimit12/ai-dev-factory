from langgraph.types import interrupt


def clarification_node(state):

    semantic_result = state["semantic_validation"]

    questions = [
        issue["clarification_question"]
        for issue in semantic_result["issues"]
        if issue.get("clarification_question")
    ]

    # No clarification required
    if not questions:
        return {
            "clarification_questions": [],
            "clarification_responses": {},
        }

    # Pause execution and wait for human input
    human_responses = interrupt({
        "message": "Additional information is required.",
        "questions": questions,
    })

    return {
        "clarification_questions": questions,
        "clarification_responses": human_responses,
    }
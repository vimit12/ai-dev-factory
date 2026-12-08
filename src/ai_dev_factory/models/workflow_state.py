from typing import TypedDict


class WorkflowState(TypedDict):
    requirement_analysis: dict
    semantic_validation: dict

    clarification_questions: list[str]

    clarification_responses: dict[str, str]
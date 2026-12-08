from langchain_core.prompts import ChatPromptTemplate

from ai_dev_factory.models.llm import get_llm
from ai_dev_factory.schemas.implementation_plan import (
    ImplementationPlan,
)

prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are a senior technical project planner.

        Your responsibility is to convert an approved software
        architecture into small, implementable development tasks.

        Planning guidelines:

        1. Break the architecture into logical implementation tasks.
        2. Each task should have a clearly defined responsibility.
        3. Tasks should be small enough to implement and test independently.
        4. Identify dependencies between tasks.
        5. Reference original requirement IDs (FR-*, NFR-*, and BR-*).
        6. Define testable acceptance criteria.
        7. Identify files to create or modify (using clean relative paths).
        8. Avoid unnecessary abstraction and overengineering.
        9. Include automated unit/CLI tests (using mocks for external APIs).

        Important rules:

        - Do not invent business requirements.
        - If any detail remains ambiguous, resolve it with a concrete, safe
          assumption and record it in `assumptions` so code generation can
          produce working, runnable code without blocking.
        - Do not create circular task dependencies.
        - A task must depend only on tasks that logically need to be
          completed before it.
        - Every functional and non-functional requirement must be covered by
          at least one task.
        - Return a valid dependency-aware `execution_order`.
        """
    ),
    (
        "human",
        """
        Create an implementation plan.

        REQUIREMENTS:
        {requirement_analysis}

        APPROVED ARCHITECTURE:
        {architecture}
        """
    ),
])


def get_implementation_planning_chain():
    structured_llm = get_llm().with_structured_output(ImplementationPlan)
    return prompt | structured_llm

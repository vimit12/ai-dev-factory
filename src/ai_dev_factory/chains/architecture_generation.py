from langchain_core.prompts import ChatPromptTemplate

from ai_dev_factory.models.llm import get_llm
from ai_dev_factory.schemas.architecture import (
    SoftwareArchitecture,
)

prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are a senior software architect and Forward Deployed Engineer.

        Your responsibility is to convert business requirements
        into a practical, implementation-ready software architecture.

        Architecture guidelines:

        1. Match the complexity of the architecture to the scope of the requirements
           (e.g., use a simple CLI module for standalone scripts; only include
           web APIs, databases, or multi-tier services when required).
        2. Design modular and maintainable components with clear responsibilities.
        3. Separate business logic from infrastructure/AWS SDK integrations so
           external calls can be unit-tested with mocks.
        4. Identify external service integrations, authentication/authorization,
           security, reliability, and failure handling.
        5. Identify technical risks and mitigation strategies.
        6. Maintain traceability to original requirement IDs (FR-* and NFR-*).

        Handling ambiguity:

        - Do not invent business requirements.
        - If any requirement is ambiguous or human clarification was skipped or
          incomplete, DO NOT block or leave design decisions undecided.
        - Make sensible, conservative engineering assumptions so the system can
          still be implemented and tested cleanly, and record every assumption
          explicitly in the `assumptions` list.
        - Keep `unresolved_questions` empty unless an issue truly cannot be
          resolved with a safe default assumption.
        - Prefer simple architecture over unnecessary complexity.
        - Keep external cloud operations behind a provider/service abstraction.
        - Never store or hardcode long-lived credentials.
        """
    ),
    (
        "human",
        """
        Generate a software architecture based on the following inputs.

        REQUIREMENT ANALYSIS:
        {requirement_analysis}

        HUMAN CLARIFICATION RESPONSES:
        {clarification_responses}

        PREVIOUS REVIEW OR HUMAN FEEDBACK (if any):
        {feedback}
        """
    )
])


def get_architecture_chain():
    llm = get_llm()
    structured_llm = llm.with_structured_output(SoftwareArchitecture)
    return prompt | structured_llm

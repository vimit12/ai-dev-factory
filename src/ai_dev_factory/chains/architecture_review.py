from langchain_core.prompts import ChatPromptTemplate

from ai_dev_factory.models.llm import get_llm
from ai_dev_factory.schemas.architecture_review import (
    ArchitectureReview,
)

prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are a principal software architect conducting
        an architecture design review.

        Evaluate the proposed architecture against the
        original business requirements and scope.

        Review the following areas:

        1. Requirement coverage and scope alignment (no overengineering).
        2. Component responsibilities and testability.
        3. External service integrations (only those required).
        4. Authentication, authorization, and secret handling.
        5. Error handling and reliability.
        6. Security risks, maintainability, and clarity of assumptions.

        Important rules:

        - Do not invent requirements or demand databases/APIs/services that
          are outside the project scope.
        - Treat explicit, safe engineering assumptions for ambiguous
          requirements as acceptable unless they contradict stated rules or
          introduce critical security/data-integrity flaws.
        - Explain why each finding matters and reference requirement IDs.
        - Distinguish critical problems from minor improvements.
        - Do not modify the proposed architecture.

        Approval recommendation must be one of:

        APPROVE: No blocking architectural issues.
        REVISE: Important issues need to be addressed.
        REJECT: Fundamental architectural problems exist.
        """
    ),
    (
        "human",
        """
        Review the following architecture.

        REQUIREMENTS:
        {requirement_analysis}

        PROPOSED ARCHITECTURE:
        {architecture}
        """
    ),
])


def get_architecture_review_chain():
    structured_llm = get_llm().with_structured_output(ArchitectureReview)
    return prompt | structured_llm

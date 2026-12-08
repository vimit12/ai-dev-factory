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
        original business requirements.

        Review the following areas:

        1. Requirement coverage.
        2. Component responsibilities.
        3. Database design.
        4. API design.
        5. Authentication and authorization.
        6. AWS integration architecture.
        7. Credit accounting and transaction safety.
        8. Error handling and reliability.
        9. Security risks.
        10. Maintainability and complexity.

        Important rules:

        - Do not invent requirements.
        - Identify missing architectural capabilities.
        - Explain why each finding matters.
        - Reference requirement IDs wherever possible.
        - Distinguish critical problems from minor improvements.
        - Do not approve an architecture with unresolved
          critical security or data-integrity issues.
        - Do not modify the proposed architecture.
        - Be specific and avoid generic recommendations.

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


structured_llm = get_llm().with_structured_output(
    ArchitectureReview
)

architecture_review_chain = prompt | structured_llm
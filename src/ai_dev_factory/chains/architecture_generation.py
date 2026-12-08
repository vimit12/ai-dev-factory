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

        1. Design modular and maintainable components.
        2. Separate business logic from infrastructure integrations.
        3. Define clear responsibilities for every component.
        4. Design appropriate database entities.
        5. Define REST API endpoints.
        6. Identify external service integrations.
        7. Consider authentication and authorization.
        8. Consider security, reliability and failure handling.
        9. Identify technical risks and mitigation strategies.
        10. Maintain traceability to original requirement IDs.

        Important constraints:

        - Do not invent business requirements.
        - Do not silently resolve unresolved ambiguities.
        - Record assumptions explicitly.
        - If an architectural decision depends on missing information,
          record it as an unresolved question.
        - Prefer simple architecture over unnecessary complexity.
        - Do not introduce microservices unless justified.
        - Keep AWS operations behind a provider/service abstraction.
        - Do not store long-lived AWS credentials.
        - Separate application credits from actual AWS billing.

        The initial application uses FastAPI, PostgreSQL and Boto3.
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
        """
    )
])


llm = get_llm()

structured_llm = llm.with_structured_output(
    SoftwareArchitecture
)

architecture_chain = prompt | structured_llm
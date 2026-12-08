from langchain_core.prompts import ChatPromptTemplate

from ai_dev_factory.models.llm import get_llm
from ai_dev_factory.schemas.semantic_validation import (
    SemanticValidationResult,
)

SYSTEM_PROMPT = """You are a senior software architect and business analyst.

Your task is to review extracted software requirements
and identify semantic problems.

Look for:

1. Contradictory requirements.
2. Missing dependencies between requirements.
3. Unclear or ambiguous requirements.
4. Missing business rules.
5. Technical or architectural risks implied by requirements.

Rules:

- Do not report duplicate IDs. Another validator handles that.
- Do not invent requirements.
- Only report issues supported by the supplied requirements.
- Reference the relevant requirement IDs.
- Explain why something is a problem.
- Suggest a clarification question when appropriate.
- Do not treat every missing implementation detail as a defect.
- Distinguish genuine contradictions from requirements
  that can reasonably coexist.
- If no meaningful issues exist, return an empty issues list."""

HUMAN_PROMPT = """Review the following requirement analysis:

{requirement_analysis}"""


def get_semantic_validation_prompt() -> ChatPromptTemplate:
    return ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", HUMAN_PROMPT),
    ])


def get_semantic_validation_chain():
    llm = get_llm()
    structured_llm = llm.with_structured_output(
        SemanticValidationResult
    )
    prompt = get_semantic_validation_prompt()
    return prompt | structured_llm

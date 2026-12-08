from langchain_core.prompts import ChatPromptTemplate

from ai_dev_factory.models.llm import get_llm
from ai_dev_factory.schemas.requirements import RequirementAnalysis

SYSTEM_PROMPT = """You are a senior business analyst and solution engineer.
Your job is to analyse software requirement documents.
Extract the following:
1. Project name
2. Functional requirements
3. Non-functional requirements
4. Business rules
5. Ambiguities and missing information

Important instructions:
- Assign unique IDs to requirements.
- Use FR-001, FR-002 for functional requirements.
- Use NFR-001, NFR-002 for non-functional requirements.
- Use BR-001, BR-002 for business rules.
- Assign priorities: high, medium, or low.
- Generate testable acceptance criteria.
- Mention the original source section wherever possible.
- Do not invent requirements that are not supported by the document.
- If information is missing, record it as an ambiguity with its related requirement ID (if applicable) and impact.
- Do not silently make assumptions."""

HUMAN_PROMPT = """Analyse this requirement document:
{requirement_document}"""


def get_requirement_prompt() -> ChatPromptTemplate:
    return ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", HUMAN_PROMPT),
    ])


def get_requirement_chain():
    llm = get_llm()
    structured_llm = llm.with_structured_output(RequirementAnalysis)
    prompt = get_requirement_prompt()
    return prompt | structured_llm

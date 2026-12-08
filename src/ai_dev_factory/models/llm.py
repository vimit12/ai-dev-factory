from langchain_openai import ChatOpenAI

from ai_dev_factory.config.settings import settings


def get_llm() -> ChatOpenAI:
    if not settings.OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY is missing")

    return ChatOpenAI(
        model=settings.OPENAI_MODEL,
        temperature=0,
    )

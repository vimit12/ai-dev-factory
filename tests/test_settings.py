"""Basic smoke tests for configuration and LLM factory."""

import pytest

from ai_dev_factory.config import Settings, settings
from ai_dev_factory.models import get_llm


def test_settings_defaults() -> None:
    """Verify settings values initialize cleanly."""
    instance = Settings()
    assert instance.OPENAI_MODEL
    assert instance.OPENAI_TEMPERATURE >= 0.0


def test_get_llm_requires_api_key(monkeypatch: pytest.MonkeyPatch) -> None:
    """Verify get_llm raises when OPENAI_API_KEY is missing."""
    monkeypatch.setattr(settings, "OPENAI_API_KEY", None)
    with pytest.raises(ValueError, match="OPENAI_API_KEY is missing"):
        get_llm()

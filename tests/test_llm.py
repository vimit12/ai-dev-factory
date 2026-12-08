from unittest.mock import MagicMock, patch

from ai_dev_factory.models.llm import get_llm


@patch("ai_dev_factory.models.llm.ChatOpenAI")
@patch("ai_dev_factory.models.llm.settings")
def test_get_llm(mock_settings, mock_chat_openai):
    mock_settings.OPENAI_API_KEY = "test-key"
    mock_settings.OPENAI_MODEL = "gpt-5.6-luna"

    get_llm()

    mock_chat_openai.assert_called_once_with(
        model="gpt-5.6-luna",
        temperature=0
    )


@patch("ai_dev_factory.models.llm.settings")
def test_missing_api_key(mock_settings):
    mock_settings.OPENAI_API_KEY = None

    try:
        get_llm()
        assert False, "Expected ValueError"
    except ValueError:
        pass
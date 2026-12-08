"""Tests for Step 3 semantic validation prompt, chain, and runner."""

from unittest.mock import MagicMock, patch

from ai_dev_factory.chains.runner import validate_semantics
from ai_dev_factory.chains.semantic_validation import (
    get_semantic_validation_chain,
    get_semantic_validation_prompt,
)
from ai_dev_factory.schemas.requirements import RequirementAnalysis
from ai_dev_factory.schemas.semantic_validation import (
    SemanticValidationResult,
)


def test_semantic_validation_prompt_formats_analysis() -> None:
    prompt = get_semantic_validation_prompt()
    messages = prompt.format_messages(requirement_analysis='{"project_name": "Demo"}')
    assert len(messages) == 2
    assert '{"project_name": "Demo"}' in messages[1].content


@patch("ai_dev_factory.chains.semantic_validation.get_llm")
def test_get_semantic_validation_chain_lazy_llm(mock_get_llm: MagicMock) -> None:
    mock_llm = MagicMock()
    mock_get_llm.return_value = mock_llm

    chain = get_semantic_validation_chain()

    mock_get_llm.assert_called_once_with()
    mock_llm.with_structured_output.assert_called_once_with(
        SemanticValidationResult
    )
    assert chain is not None


@patch("ai_dev_factory.chains.runner.get_semantic_validation_chain")
def test_validate_semantics_invokes_chain(mock_get_chain: MagicMock) -> None:
    expected = SemanticValidationResult(
        has_issues=False,
        issues=[],
        overall_assessment="Requirements are consistent.",
    )
    mock_chain = MagicMock()
    mock_chain.invoke.return_value = expected
    mock_get_chain.return_value = mock_chain

    analysis = RequirementAnalysis(project_name="Cloud Resource Manager")
    result = validate_semantics(analysis)

    assert result == expected
    mock_chain.invoke.assert_called_once_with({
        "requirement_analysis": analysis.model_dump_json(indent=2),
    })

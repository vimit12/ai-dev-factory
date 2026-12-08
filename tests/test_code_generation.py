"""Tests for Step 10 code generation, verification, and repair loop."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from ai_dev_factory.core.run_code_generation import (
    generate_codebase,
    resolve_safe_path,
)
from ai_dev_factory.schemas.architecture import SoftwareArchitecture
from ai_dev_factory.schemas.code_generation import (
    CodeGenerationResult,
    GeneratedFile,
)
from ai_dev_factory.schemas.implementation_plan import (
    ImplementationPlan,
    ImplementationTask,
    TaskType,
)
from ai_dev_factory.schemas.requirements import RequirementAnalysis


def _sample_inputs() -> tuple[
    RequirementAnalysis, SoftwareArchitecture, ImplementationPlan
]:
    analysis = RequirementAnalysis(project_name="Ambiguous Demo")
    architecture = SoftwareArchitecture(
        project_name="Ambiguous Demo",
        architecture_overview="Single CLI module",
        assumptions=["Default to us-east-1 when region is omitted."],
    )
    plan = ImplementationPlan(
        project_name="Ambiguous Demo",
        summary="Build and test demo CLI.",
        tasks=[
            ImplementationTask(
                task_id="T001",
                title="Implement app",
                description="Write app.py",
                task_type=TaskType.BACKEND,
                files_to_create=["app.py"],
            ),
            ImplementationTask(
                task_id="T002",
                title="Add tests",
                description="Write test_app.py",
                task_type=TaskType.TESTING,
                dependencies=["T001"],
                files_to_create=["tests/test_app.py"],
            ),
        ],
        execution_order=["T002", "T001"],
        assumptions=["Return exit code 0 on success."],
    )
    return analysis, architecture, plan


def test_resolve_safe_path_blocks_traversal(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        resolve_safe_path(tmp_path, "../escape.py")
    with pytest.raises(ValueError):
        resolve_safe_path(tmp_path, "/etc/passwd")


@patch("ai_dev_factory.core.run_code_generation.get_code_generation_chain")
def test_generate_codebase_orders_tasks_and_passes_tests(
    mock_get_codegen_chain: MagicMock,
    tmp_path: Path,
) -> None:
    analysis, architecture, plan = _sample_inputs()

    invoked_tasks: list[str] = []

    def fake_invoke(payload: dict) -> CodeGenerationResult:
        invoked_tasks.append(payload["current_task"])
        if '"T002"' in payload["current_task"]:
            return CodeGenerationResult(
                files=[
                    GeneratedFile(
                        path="tests/test_app.py",
                        content=(
                            "from app import greet\n\n"
                            "def test_greet():\n"
                            "    assert greet() == 'ok'\n"
                        ),
                        summary="Add unit test",
                    )
                ],
                assumptions_applied=["Mock external dependencies in tests."],
            )
        return CodeGenerationResult(
            files=[
                GeneratedFile(
                    path="app.py",
                    content="def greet() -> str:\n    return 'ok'\n",
                    summary="Implement greet",
                )
            ],
            assumptions_applied=[],
        )

    mock_chain = MagicMock()
    mock_chain.invoke.side_effect = fake_invoke
    mock_get_codegen_chain.return_value = mock_chain

    result = generate_codebase(
        requirement_analysis=analysis,
        architecture=architecture,
        plan=plan,
        output_root=tmp_path,
    )

    assert '"T002"' in invoked_tasks[0]
    assert '"T001"' in invoked_tasks[1]
    assert result["tests_passed"] is True
    assert result["repair_attempts"] == 0
    assert result["files_written"] == ["app.py", "tests/test_app.py"]
    assert "Default to us-east-1 when region is omitted." in result["assumptions_applied"]
    assert "Return exit code 0 on success." in result["assumptions_applied"]
    assert "Mock external dependencies in tests." in result["assumptions_applied"]


@patch("ai_dev_factory.core.run_code_generation.get_code_repair_chain")
@patch("ai_dev_factory.core.run_code_generation.get_code_generation_chain")
def test_generate_codebase_repairs_failing_code(
    mock_get_codegen_chain: MagicMock,
    mock_get_repair_chain: MagicMock,
    tmp_path: Path,
) -> None:
    analysis, architecture, plan = _sample_inputs()

    codegen_chain = MagicMock()
    codegen_chain.invoke.side_effect = [
        CodeGenerationResult(
            files=[
                GeneratedFile(
                    path="tests/test_app.py",
                    content=(
                        "from app import greet\n\n"
                        "def test_greet():\n"
                        "    assert greet() == 'ok'\n"
                    ),
                    summary="Test greet",
                )
            ]
        ),
        CodeGenerationResult(
            files=[
                GeneratedFile(
                    path="app.py",
                    content="def greet() -> str:\n    return 'broken'\n",
                    summary="Broken initial implementation",
                )
            ]
        ),
    ]
    mock_get_codegen_chain.return_value = codegen_chain

    repair_chain = MagicMock()
    repair_chain.invoke.return_value = CodeGenerationResult(
        files=[
            GeneratedFile(
                path="app.py",
                content="def greet() -> str:\n    return 'ok'\n",
                summary="Fix greet return value",
            )
        ],
        assumptions_applied=["Ensure greet returns 'ok'."],
    )
    mock_get_repair_chain.return_value = repair_chain

    result = generate_codebase(
        requirement_analysis=analysis,
        architecture=architecture,
        plan=plan,
        output_root=tmp_path,
        max_repair_attempts=2,
    )

    assert result["tests_passed"] is True
    assert result["repair_attempts"] == 1
    assert "Ensure greet returns 'ok'." in result["assumptions_applied"]
    assert (tmp_path / "ambiguous_demo" / "app.py").read_text(encoding="utf-8").endswith(
        "return 'ok'\n"
    )


def test_run_project_auto_pipeline_end_to_end(tmp_path: Path) -> None:
    import run_project
    from ai_dev_factory.schemas.architecture_review import ArchitectureReview
    from ai_dev_factory.schemas.semantic_validation import (
        SemanticValidationResult,
    )
    from ai_dev_factory.schemas.requirements import (
        Ambiguity,
        FunctionalRequirement,
        Priority,
    )

    req_file = tmp_path / "req.md"
    req_file.write_text("# Demo\nBuild a greeting CLI.", encoding="utf-8")

    analysis = RequirementAnalysis(
        project_name="Ambiguous Demo",
        functional_requirements=[
            FunctionalRequirement(
                id="FR-001",
                description="Print greeting",
                priority=Priority.HIGH,
            )
        ],
        ambiguities=[
            Ambiguity(
                question="What greeting text?",
                related_requirement_id="FR-001",
                impact="Output format",
            )
        ],
    )
    semantic = SemanticValidationResult(
        has_issues=True,
        issues=[],
        overall_assessment="Minor ambiguity.",
    )
    architecture = SoftwareArchitecture(
        project_name="Ambiguous Demo",
        architecture_overview="CLI script",
        assumptions=["Default greeting is 'ok'."],
    )
    review = ArchitectureReview(
        approval_recommendation="APPROVE",
        overall_assessment="Looks good.",
    )
    plan = ImplementationPlan(
        project_name="Ambiguous Demo",
        summary="CLI + test",
        tasks=[
            ImplementationTask(
                task_id="T001",
                title="Create app and test",
                description="Write app.py and test_app.py",
                task_type=TaskType.BACKEND,
                related_requirement_ids=["FR-001"],
                files_to_create=["app.py", "tests/test_app.py"],
            )
        ],
        execution_order=["T001"],
    )

    codegen_chain = MagicMock()
    codegen_chain.invoke.return_value = CodeGenerationResult(
        files=[
            GeneratedFile(
                path="app.py",
                content="def greet() -> str:\n    return 'ok'\n",
                summary="App",
            ),
            GeneratedFile(
                path="tests/test_app.py",
                content="from app import greet\n\ndef test_greet():\n    assert greet() == 'ok'\n",
                summary="Test",
            ),
        ],
        assumptions_applied=["Default greeting is 'ok'."],
    )

    with (
        patch("run_project.analyse_requirements", return_value=analysis),
        patch("run_project.validate_semantics", return_value=semantic),
        patch("run_project.generate_architecture", return_value=architecture),
        patch(
            "run_project.review_architecture",
            return_value={"traceability_issues": [], "architecture_review": review},
        ),
        patch(
            "run_project.generate_implementation_plan",
            return_value=(plan, []),
        ),
        patch(
            "ai_dev_factory.core.run_code_generation.get_code_generation_chain",
            return_value=codegen_chain,
        ),
        patch.object(run_project, "__file__", str(tmp_path / "run_project.py")),
    ):
        exit_code = run_project.main(["--requirement", str(req_file), "--auto"])

    assert exit_code == 0
    assert (tmp_path / "generated" / "ambiguous_demo" / "app.py").is_file()
    assert (tmp_path / "generated" / "ambiguous_demo" / "tests" / "test_app.py").is_file()

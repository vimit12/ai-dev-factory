import json
import os
from pathlib import Path
import re
import subprocess
import sys

from ai_dev_factory.chains.code_generation import (
    get_code_generation_chain,
    get_code_repair_chain,
)
from ai_dev_factory.schemas.architecture import SoftwareArchitecture
from ai_dev_factory.schemas.implementation_plan import (
    ImplementationPlan,
    ImplementationTask,
)
from ai_dev_factory.schemas.requirements import RequirementAnalysis


def slugify_project_name(project_name: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "_", project_name.strip().lower()).strip("_")
    return slug or "generated_project"


def resolve_safe_path(output_dir: Path, relative_path: str) -> Path:
    cleaned = relative_path.strip()
    if not cleaned:
        raise ValueError("Generated file path cannot be empty.")

    candidate = Path(cleaned)
    if candidate.is_absolute() or ".." in candidate.parts:
        raise ValueError(f"Unsafe generated file path: {relative_path}")

    base = output_dir.resolve()
    resolved = (base / candidate).resolve()
    if resolved != base and base not in resolved.parents:
        raise ValueError(f"Path escapes output directory: {relative_path}")
    return resolved


def _ordered_tasks(plan: ImplementationPlan) -> list[ImplementationTask]:
    by_id = {task.task_id: task for task in plan.tasks}
    ordered: list[ImplementationTask] = []
    seen: set[str] = set()

    for task_id in plan.execution_order:
        task = by_id.get(task_id)
        if task is not None and task_id not in seen:
            ordered.append(task)
            seen.add(task_id)

    for task in plan.tasks:
        if task.task_id not in seen:
            ordered.append(task)
            seen.add(task.task_id)

    return ordered


def _merge_assumptions(existing: list[str], additions: list[str]) -> list[str]:
    merged = list(existing)
    seen = set(existing)
    for item in additions:
        normalized = item.strip()
        if normalized and normalized not in seen:
            merged.append(normalized)
            seen.add(normalized)
    return merged


def _format_existing_files(files: dict[str, str]) -> str:
    if not files:
        return "(none yet)"
    sections = []
    for path in sorted(files):
        sections.append(f"--- {path} ---\n{files[path]}")
    return "\n\n".join(sections)


def _write_generated_files(
    output_dir: Path,
    files,
    existing_files: dict[str, str],
) -> None:
    for generated_file in files:
        target_path = resolve_safe_path(output_dir, generated_file.path)
        target_path.parent.mkdir(parents=True, exist_ok=True)
        target_path.write_text(generated_file.content, encoding="utf-8")
        rel_posix = target_path.relative_to(output_dir.resolve()).as_posix()
        existing_files[rel_posix] = generated_file.content


def verify_generated_project(output_dir: Path) -> tuple[bool, str]:
    py_files = sorted(output_dir.rglob("*.py"))
    if py_files:
        compile_proc = subprocess.run(
            [sys.executable, "-m", "py_compile", *[str(p) for p in py_files]],
            cwd=str(output_dir),
            capture_output=True,
            text=True,
        )
        if compile_proc.returncode != 0:
            output = "\n".join(
                part for part in (compile_proc.stdout, compile_proc.stderr) if part
            )
            return False, f"py_compile failed:\n{output}"

    env = os.environ.copy()
    python_paths = [str(output_dir)]
    src_dir = output_dir / "src"
    if src_dir.is_dir():
        python_paths.insert(0, str(src_dir))
    if env.get("PYTHONPATH"):
        python_paths.append(env["PYTHONPATH"])
    env["PYTHONPATH"] = os.pathsep.join(python_paths)

    pytest_proc = subprocess.run(
        [sys.executable, "-m", "pytest"],
        cwd=str(output_dir),
        env=env,
        capture_output=True,
        text=True,
    )
    combined_output = "\n".join(
        part for part in (pytest_proc.stdout, pytest_proc.stderr) if part
    ).strip()

    if pytest_proc.returncode == 0:
        return True, combined_output

    return False, f"pytest exited with code {pytest_proc.returncode}:\n{combined_output}"


def generate_codebase(
    requirement_analysis: RequirementAnalysis,
    architecture: SoftwareArchitecture,
    plan: ImplementationPlan,
    output_root: Path | None = None,
    max_repair_attempts: int = 2,
) -> dict:
    root = output_root or (Path.cwd() / "generated")
    output_dir = root / slugify_project_name(plan.project_name)
    output_dir.mkdir(parents=True, exist_ok=True)

    existing_files: dict[str, str] = {}
    assumptions = _merge_assumptions(
        [],
        list(architecture.assumptions) + list(plan.assumptions),
    )

    plan_context = json.dumps(
        {
            "project_name": plan.project_name,
            "summary": plan.summary,
            "execution_order": plan.execution_order,
            "assumptions": plan.assumptions,
        },
        indent=2,
    )
    req_json = requirement_analysis.model_dump_json(indent=2)
    arch_json = architecture.model_dump_json(indent=2)

    codegen_chain = get_code_generation_chain()
    for task in _ordered_tasks(plan):
        result = codegen_chain.invoke({
            "requirement_analysis": req_json,
            "architecture": arch_json,
            "plan_context": plan_context,
            "current_task": task.model_dump_json(indent=2),
            "existing_files": _format_existing_files(existing_files),
            "prior_assumptions": "\n".join(f"- {a}" for a in assumptions) or "(none)",
        })
        _write_generated_files(output_dir, result.files, existing_files)
        assumptions = _merge_assumptions(assumptions, result.assumptions_applied)

    tests_passed, test_output = verify_generated_project(output_dir)
    repair_attempts = 0

    if not tests_passed and max_repair_attempts > 0:
        repair_chain = get_code_repair_chain()
        for _ in range(max_repair_attempts):
            repair_attempts += 1
            repair_result = repair_chain.invoke({
                "requirement_analysis": req_json,
                "architecture": arch_json,
                "existing_files": _format_existing_files(existing_files),
                "prior_assumptions": "\n".join(f"- {a}" for a in assumptions) or "(none)",
                "failure_output": test_output,
            })
            _write_generated_files(output_dir, repair_result.files, existing_files)
            assumptions = _merge_assumptions(
                assumptions,
                repair_result.assumptions_applied,
            )
            tests_passed, test_output = verify_generated_project(output_dir)
            if tests_passed:
                break

    return {
        "output_dir": output_dir,
        "files_written": sorted(existing_files),
        "assumptions_applied": assumptions,
        "tests_passed": tests_passed,
        "test_output": test_output,
        "repair_attempts": repair_attempts,
    }

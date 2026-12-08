"""UI-agnostic workflow orchestration helpers for Streamlit and other frontends."""

from pathlib import Path
from uuid import uuid4

from langgraph.types import Command

from ai_dev_factory.chains.requirement_validation import (
    validate_requirement_analysis,
)
from ai_dev_factory.chains.runner import (
    analyse_requirements,
    validate_semantics,
)
from ai_dev_factory.core.architecture_approval import (
    architecture_approval_graph,
)
from ai_dev_factory.core.clarification_graph import clarification_graph
from ai_dev_factory.core.run_architecture import generate_architecture
from ai_dev_factory.core.run_architecture_review import review_architecture
from ai_dev_factory.core.run_clarification import DEFAULT_ASSUMPTION_NOTE
from ai_dev_factory.core.run_code_generation import generate_codebase
from ai_dev_factory.core.run_planner import generate_implementation_plan


def start_requirement_analysis(
    requirement_document: str,
    thread_id: str | None = None,
) -> dict:
    """Run Steps 1-3 and start Step 4 clarification graph."""
    analysis = analyse_requirements(requirement_document)
    validation_report = validate_requirement_analysis(analysis)
    semantic_result = validate_semantics(analysis)

    clarification_thread_id = thread_id or f"clarification-{uuid4().hex}"
    config = {"configurable": {"thread_id": clarification_thread_id}}
    initial_state = {
        "requirement_analysis": analysis.model_dump(),
        "semantic_validation": semantic_result.model_dump(),
        "clarification_questions": [],
        "clarification_responses": {},
    }
    clarification_state = clarification_graph.invoke(initial_state, config=config)

    questions: list[str] = []
    if "__interrupt__" in clarification_state:
        questions = clarification_state["__interrupt__"][0].value["questions"]

    return {
        "analysis": analysis,
        "validation_report": validation_report,
        "semantic_result": semantic_result,
        "clarification_thread_id": clarification_thread_id,
        "clarification_questions": questions,
        "clarification_responses": clarification_state.get(
            "clarification_responses", {}
        ),
    }


def submit_clarification_answers(
    clarification_thread_id: str,
    questions: list[str],
    answers: dict[str, str] | None = None,
) -> dict[str, str]:
    """Resume clarification graph; blank answers default to safe assumptions."""
    if not questions:
        return {}

    provided = answers or {}
    normalized = {
        question: (provided.get(question, "").strip() or DEFAULT_ASSUMPTION_NOTE)
        for question in questions
    }
    config = {"configurable": {"thread_id": clarification_thread_id}}
    resumed = clarification_graph.invoke(Command(resume=normalized), config=config)
    return resumed.get("clarification_responses", normalized)


def prepare_architecture_for_approval(
    analysis,
    clarification_responses: dict[str, str],
    feedback: str = "",
    approval_thread_id: str | None = None,
) -> dict:
    """Run Steps 5-6 and pause Step 7 approval graph for UI review."""
    architecture = generate_architecture(
        requirement_analysis=analysis.model_dump(),
        clarification_responses=clarification_responses,
        feedback=feedback,
    )
    review_result = review_architecture(
        requirement_analysis=analysis,
        architecture=architecture,
    )

    thread_id = approval_thread_id or f"approval-{uuid4().hex}"
    config = {"configurable": {"thread_id": thread_id}}
    approval_state = architecture_approval_graph.invoke(
        {
            "architecture": architecture.model_dump(),
            "architecture_review": review_result["architecture_review"].model_dump(),
            "approval_status": "pending",
            "human_feedback": "",
        },
        config=config,
    )

    return {
        "architecture": architecture,
        "traceability_issues": review_result["traceability_issues"],
        "architecture_review": review_result["architecture_review"],
        "approval_thread_id": thread_id,
        "approval_state": approval_state,
    }


def submit_architecture_decision(
    approval_thread_id: str,
    decision: str,
    feedback: str = "",
) -> dict:
    """Resume Step 7 approval graph with approve, revise, or reject."""
    if decision not in {"approve", "revise", "reject"}:
        raise ValueError(f"Unsupported approval decision: {decision}")

    config = {"configurable": {"thread_id": approval_thread_id}}
    return architecture_approval_graph.invoke(
        Command(resume={"decision": decision, "feedback": feedback.strip()}),
        config=config,
    )


def run_plan_and_codegen(
    analysis,
    architecture,
    output_root: Path | None = None,
) -> dict:
    """Run Steps 8-10: plan, validate, generate code, and run tests."""
    plan, plan_issues = generate_implementation_plan(analysis, architecture)
    if plan_issues:
        return {
            "plan": plan,
            "plan_issues": plan_issues,
            "code_result": None,
        }
    code_result = generate_codebase(
        requirement_analysis=analysis,
        architecture=architecture,
        plan=plan,
        output_root=output_root,
    )
    return {
        "plan": plan,
        "plan_issues": plan_issues,
        "code_result": code_result,
    }

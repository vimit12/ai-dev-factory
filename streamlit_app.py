"""Streamlit web UI for the AI Dev Factory pipeline."""

from pathlib import Path

import streamlit as st

from ai_dev_factory.core.workflow_service import (
    prepare_architecture_for_approval,
    run_plan_and_codegen,
    start_requirement_analysis,
    submit_architecture_decision,
    submit_clarification_answers,
)

PROJECT_ROOT = Path(__file__).resolve().parent
REQUIREMENTS_DIR = PROJECT_ROOT / "requirements"
GENERATED_ROOT = PROJECT_ROOT / "generated"

STAGE_LABELS = {
    "input": "1. Requirements",
    "clarification": "2. Clarification",
    "approval": "3. Architecture & Approval",
    "complete": "4. Plan & Generated Code",
    "rejected": "Rejected",
}


def _init_state() -> None:
    defaults = {
        "stage": "input",
        "requirement_text": "",
        "analysis": None,
        "validation_report": None,
        "semantic_result": None,
        "clarification_thread_id": None,
        "clarification_questions": [],
        "clarification_responses": {},
        "architecture": None,
        "traceability_issues": [],
        "architecture_review": None,
        "approval_thread_id": None,
        "plan": None,
        "plan_issues": [],
        "code_result": None,
        "rejection_reason": "",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def _reset_state() -> None:
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    _init_state()


def _list_requirement_files() -> list[Path]:
    if not REQUIREMENTS_DIR.is_dir():
        return []
    return sorted(REQUIREMENTS_DIR.glob("*.md"))


def _render_analysis_summary() -> None:
    analysis = st.session_state["analysis"]
    validation = st.session_state["validation_report"]
    semantic = st.session_state["semantic_result"]
    if analysis is None:
        return

    with st.expander("Requirement Analysis, Validation & Semantic Review", expanded=False):
        col1, col2, col3 = st.columns(3)
        col1.metric("Functional Reqs", len(analysis.functional_requirements))
        col2.metric("Non-Functional Reqs", len(analysis.non_functional_requirements))
        col3.metric("Semantic Issues", len(semantic.issues) if semantic else 0)

        tab_req, tab_val, tab_sem = st.tabs(
            ["Extracted Requirements", "Structural Validation", "Semantic Validation"]
        )
        with tab_req:
            st.json(analysis.model_dump())
        with tab_val:
            st.json(validation.model_dump())
        with tab_sem:
            st.json(semantic.model_dump())


def _render_input_stage() -> None:
    st.subheader("Step 1: Provide Software Requirements")

    available_files = _list_requirement_files()
    source_mode = st.radio(
        "Requirement Source",
        ["Select existing Markdown file", "Paste / write requirements", "Upload Markdown file"],
        horizontal=True,
    )

    requirement_text = st.session_state["requirement_text"]

    if source_mode == "Select existing Markdown file":
        if available_files:
            selected = st.selectbox(
                "Choose requirement file",
                available_files,
                format_func=lambda p: p.name,
            )
            file_content = selected.read_text(encoding="utf-8")
            requirement_text = st.text_area(
                "Requirement Document (editable)",
                value=file_content,
                height=300,
            )
        else:
            st.info("No .md files found in requirements/. Switch to paste or upload.")
    elif source_mode == "Upload Markdown file":
        uploaded = st.file_uploader("Upload .md or .txt requirement", type=["md", "txt"])
        if uploaded is not None:
            requirement_text = uploaded.read().decode("utf-8")
            st.text_area("Uploaded Preview", value=requirement_text, height=260, disabled=True)
    else:
        requirement_text = st.text_area(
            "Enter requirement specification (Markdown)",
            value=requirement_text,
            height=300,
            placeholder="# My Project\nDescribe what the system should do...",
        )

    if st.button("Analyse Requirements", type="primary", disabled=not requirement_text.strip()):
        st.session_state["requirement_text"] = requirement_text
        with st.spinner("Extracting requirements, validating structure, and checking semantics..."):
            step_data = start_requirement_analysis(requirement_text)
            st.session_state["analysis"] = step_data["analysis"]
            st.session_state["validation_report"] = step_data["validation_report"]
            st.session_state["semantic_result"] = step_data["semantic_result"]
            st.session_state["clarification_thread_id"] = step_data["clarification_thread_id"]
            st.session_state["clarification_questions"] = step_data["clarification_questions"]
            st.session_state["clarification_responses"] = step_data["clarification_responses"]

            if step_data["clarification_questions"]:
                st.session_state["stage"] = "clarification"
            else:
                with st.spinner("Generating and reviewing software architecture..."):
                    arch_data = prepare_architecture_for_approval(
                        analysis=step_data["analysis"],
                        clarification_responses=step_data["clarification_responses"],
                    )
                    _store_architecture_state(arch_data)
                    st.session_state["stage"] = "approval"
        st.rerun()


def _store_architecture_state(arch_data: dict) -> None:
    st.session_state["architecture"] = arch_data["architecture"]
    st.session_state["traceability_issues"] = arch_data["traceability_issues"]
    st.session_state["architecture_review"] = arch_data["architecture_review"]
    st.session_state["approval_thread_id"] = arch_data["approval_thread_id"]


def _render_clarification_stage() -> None:
    st.subheader("Step 2: Clarify Ambiguities (Optional)")
    st.info(
        "Answer any questions below, or leave fields blank / click Skip to let the factory "
        "apply safe default engineering assumptions and still generate working code."
    )
    _render_analysis_summary()

    questions: list[str] = st.session_state["clarification_questions"]
    answers: dict[str, str] = {}
    with st.form("clarification_form"):
        for idx, question in enumerate(questions):
            answers[question] = st.text_area(
                f"Q{idx + 1}: {question}",
                key=f"clarification_q_{idx}",
                placeholder="Optional: enter clarification or leave blank for default assumption...",
                height=80,
            )
        col_submit, col_skip = st.columns(2)
        submitted = col_submit.form_submit_button(
            "Submit & Generate Architecture", type="primary"
        )
        skipped = col_skip.form_submit_button("Skip All (Use Default Assumptions)")

    if submitted or skipped:
        payload = {} if skipped else answers
        with st.spinner("Generating and reviewing software architecture..."):
            responses = submit_clarification_answers(
                clarification_thread_id=st.session_state["clarification_thread_id"],
                questions=questions,
                answers=payload,
            )
            st.session_state["clarification_responses"] = responses
            arch_data = prepare_architecture_for_approval(
                analysis=st.session_state["analysis"],
                clarification_responses=responses,
            )
            _store_architecture_state(arch_data)
            st.session_state["stage"] = "approval"
        st.rerun()


def _render_approval_stage() -> None:
    st.subheader("Step 3: Architecture Review & Approval")
    _render_analysis_summary()

    architecture = st.session_state["architecture"]
    review = st.session_state["architecture_review"]
    traceability_issues = st.session_state["traceability_issues"]

    rec = review.approval_recommendation
    st.markdown(f"**Reviewer Recommendation:** `{rec}`")
    st.write(review.overall_assessment)

    if traceability_issues:
        st.warning("Traceability issues:\n" + "\n".join(f"- {i}" for i in traceability_issues))

    tab_arch, tab_review, tab_assump = st.tabs(
        ["Architecture Details", "Review Findings", "Assumptions"]
    )
    with tab_arch:
        st.json(architecture.model_dump())
    with tab_review:
        st.json(review.model_dump())
    with tab_assump:
        if architecture.assumptions:
            for item in architecture.assumptions:
                st.markdown(f"- {item}")
        else:
            st.write("No additional assumptions recorded yet.")

    st.divider()
    feedback = st.text_area(
        "Feedback (required only if requesting revision or rejecting)",
        placeholder="Describe any architectural changes you want before generating code...",
    )

    col_approve, col_revise, col_reject = st.columns(3)

    if col_approve.button("Approve & Generate Code", type="primary", use_container_width=True):
        submit_architecture_decision(
            approval_thread_id=st.session_state["approval_thread_id"],
            decision="approve",
        )
        with st.spinner("Planning tasks, generating code, and running automated tests..."):
            result = run_plan_and_codegen(
                analysis=st.session_state["analysis"],
                architecture=architecture,
                output_root=GENERATED_ROOT,
            )
            st.session_state["plan"] = result["plan"]
            st.session_state["plan_issues"] = result["plan_issues"]
            st.session_state["code_result"] = result["code_result"]
            st.session_state["stage"] = "complete"
        st.rerun()

    if col_revise.button("Revise Architecture", use_container_width=True):
        if not feedback.strip():
            st.error("Please enter revision feedback before clicking Revise Architecture.")
        else:
            submit_architecture_decision(
                approval_thread_id=st.session_state["approval_thread_id"],
                decision="revise",
                feedback=feedback,
            )
            with st.spinner("Revising and re-reviewing architecture..."):
                arch_data = prepare_architecture_for_approval(
                    analysis=st.session_state["analysis"],
                    clarification_responses=st.session_state["clarification_responses"],
                    feedback=feedback,
                )
                _store_architecture_state(arch_data)
            st.rerun()

    if col_reject.button("Reject", use_container_width=True):
        submit_architecture_decision(
            approval_thread_id=st.session_state["approval_thread_id"],
            decision="reject",
            feedback=feedback,
        )
        st.session_state["rejection_reason"] = feedback or "Rejected by user."
        st.session_state["stage"] = "rejected"
        st.rerun()


def _render_complete_stage() -> None:
    st.subheader("Step 4: Generated Codebase & Verification")
    code_result = st.session_state["code_result"]
    plan = st.session_state["plan"]
    plan_issues = st.session_state["plan_issues"]
    output_dir = Path(code_result["output_dir"])

    col1, col2, col3 = st.columns(3)
    col1.metric("Files Generated", len(code_result["files_written"]))
    col2.metric("Repair Attempts", code_result["repair_attempts"])
    col3.metric("Tests Passed", "Passed" if code_result["tests_passed"] else "Failed")

    if code_result["tests_passed"]:
        st.success(f"Codebase generated and verified in `{output_dir}`")
    else:
        st.warning(
            f"Codebase generated in `{output_dir}`, but verification tests reported failures."
        )

    tab_files, tab_tests, tab_assump, tab_plan = st.tabs(
        ["Generated Files", "Test Output", "Assumptions Applied", "Implementation Plan"]
    )

    with tab_files:
        files_written: list[str] = code_result["files_written"]
        if files_written:
            selected_rel = st.selectbox("Inspect generated file", files_written)
            content = (output_dir / selected_rel).read_text(encoding="utf-8")
            ext = Path(selected_rel).suffix.lstrip(".")
            lang = {"py": "python", "md": "markdown", "json": "json"}.get(ext, "text")
            st.download_button(
                f"Download {Path(selected_rel).name}",
                data=content,
                file_name=Path(selected_rel).name,
            )
            st.code(content, language=lang)
        else:
            st.info("No files were generated.")

    with tab_tests:
        st.code(code_result["test_output"] or "(no test output)", language="text")

    with tab_assump:
        assumptions = code_result["assumptions_applied"]
        if assumptions:
            for item in assumptions:
                st.markdown(f"- {item}")
        else:
            st.write("No additional assumptions were needed.")

    with tab_plan:
        if plan_issues:
            st.warning("Plan validation warnings:\n" + "\n".join(f"- {i}" for i in plan_issues))
        st.json(plan.model_dump())


def _render_rejected_stage() -> None:
    st.error("Architecture was rejected.")
    st.write(f"Reason: {st.session_state['rejection_reason']}")


def main() -> None:
    st.set_page_config(page_title="AI Dev Factory", layout="wide")
    _init_state()

    st.title("AI Dev Factory")
    st.caption(
        "Turn requirement documents into validated architecture, implementation plans, "
        "and tested codebases — directly in the browser."
    )

    with st.sidebar:
        st.header("Pipeline Progress")
        current = st.session_state["stage"]
        for key, label in STAGE_LABELS.items():
            if key == "rejected" and current != "rejected":
                continue
            prefix = "👉 " if key == current else "• "
            st.write(f"{prefix}{label}")
        st.divider()
        if st.button("Start New Run", use_container_width=True):
            _reset_state()
            st.rerun()

    stage = st.session_state["stage"]
    if stage == "input":
        _render_input_stage()
    elif stage == "clarification":
        _render_clarification_stage()
    elif stage == "approval":
        _render_approval_stage()
    elif stage == "complete":
        _render_complete_stage()
    elif stage == "rejected":
        _render_rejected_stage()


if __name__ == "__main__":
    main()

import argparse
from pathlib import Path

from ai_dev_factory.chains.requirement_validation import (
    validate_requirement_analysis,
)
from ai_dev_factory.chains.runner import (
    analyse_requirements,
    validate_semantics,
)
from ai_dev_factory.core.run_approval import approve_architecture
from ai_dev_factory.core.run_architecture import generate_architecture
from ai_dev_factory.core.run_architecture_review import review_architecture
from ai_dev_factory.core.run_clarification import run_clarification
from ai_dev_factory.core.run_code_generation import generate_codebase
from ai_dev_factory.core.run_planner import generate_implementation_plan


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run the AI Dev Factory end-to-end pipeline."
    )
    parser.add_argument(
        "--requirement",
        type=Path,
        default=Path(__file__).parent / "requirements" / "cloud_resource_manager.md",
        help="Path to the requirement markdown file.",
    )
    parser.add_argument(
        "--auto",
        action="store_true",
        help="Auto-apply default assumptions for clarifications and auto-approve architecture.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    requirement_document = args.requirement.read_text(encoding="utf-8")

    # Step 1: Analyse requirements
    analysis = analyse_requirements(requirement_document)
    print("\n========== REQUIREMENT ANALYSIS ==========\n")
    print(analysis.model_dump_json(indent=2))

    # Step 2: Validate requirements
    validation_report = validate_requirement_analysis(analysis)
    print("\n========== VALIDATION REPORT ==========\n")
    print(validation_report.model_dump_json(indent=2))

    # Step 3: Semantic validation
    semantic_result = validate_semantics(analysis)
    print("\n========== SEMANTIC VALIDATION ==========\n")
    print(semantic_result.model_dump_json(indent=2))

    # Step 4: Clarification (empty answers fall back to safe assumptions)
    final_state = run_clarification(
        requirement_analysis=analysis.model_dump(),
        semantic_validation=semantic_result.model_dump(),
        auto_assume=args.auto,
    )
    clarification_responses = final_state.get("clarification_responses", {})
    print("\n========== CLARIFICATION RESPONSES ==========\n")
    print(clarification_responses)

    # Step 5–7: Generate, review, and approve architecture (with revision loop)
    feedback = ""
    while True:
        architecture = generate_architecture(
            requirement_analysis=analysis.model_dump(),
            clarification_responses=clarification_responses,
            feedback=feedback,
        )
        print("\n========== SOFTWARE ARCHITECTURE ==========\n")
        print(architecture.model_dump_json(indent=2))

        review_result = review_architecture(
            requirement_analysis=analysis,
            architecture=architecture,
        )
        print("\n========== ARCHITECTURE TRACEABILITY ==========\n")
        for issue in review_result["traceability_issues"]:
            print("-", issue)
        print("\n========== ARCHITECTURE REVIEW ==========\n")
        print(review_result["architecture_review"].model_dump_json(indent=2))

        approval_result = approve_architecture(
            architecture,
            review_result["architecture_review"],
            auto_approve=args.auto,
        )
        status = approval_result["approval_status"]
        if status == "approve":
            break
        if status == "revise":
            feedback = approval_result.get("human_feedback", "")
            print("\nRevising architecture based on feedback...\n")
            continue

        print("\nArchitecture was rejected.")
        print("Reason:", approval_result.get("human_feedback", ""))
        return 1

    # Step 8: Generate implementation plan
    plan, plan_issues = generate_implementation_plan(analysis, architecture)
    print("\n========== IMPLEMENTATION PLAN ==========\n")
    print(plan.model_dump_json(indent=2))

    # Step 9: Validate implementation plan
    print("\n========== PLAN VALIDATION ==========\n")
    if plan_issues:
        for issue in plan_issues:
            print("-", issue)
    else:
        print("Implementation plan passed validation.")

    # Step 10: Generate & verify codebase
    code_result = generate_codebase(
        requirement_analysis=analysis,
        architecture=architecture,
        plan=plan,
        output_root=Path(__file__).parent / "generated",
    )
    print("\n========== CODE GENERATION & VERIFICATION ==========\n")
    print(f"Output directory: {code_result['output_dir']}")
    print("Files generated:")
    for file_path in code_result["files_written"]:
        print(f"- {file_path}")
    print("Assumptions applied:")
    for assumption in code_result["assumptions_applied"]:
        print(f"- {assumption}")
    print(f"Repair attempts: {code_result['repair_attempts']}")
    print(f"Tests passed: {code_result['tests_passed']}")
    if code_result["test_output"]:
        print("\nTest output:\n" + code_result["test_output"])

    return 0 if code_result["tests_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

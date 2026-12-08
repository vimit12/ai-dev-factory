from pathlib import Path

from ai_dev_factory.chains.requirement_validation import (
    validate_requirement_analysis,
)
from ai_dev_factory.chains.runner import (
    analyse_requirements,
    validate_semantics,
)
from ai_dev_factory.core.run_clarification import (
    run_clarification,
)
from ai_dev_factory.core.run_architecture import (
    generate_architecture,
)
from ai_dev_factory.core.run_architecture_review import (
    review_architecture,
)

from ai_dev_factory.core.run_approval import (
    approve_architecture,
)

from ai_dev_factory.core.run_planner import (
    generate_implementation_plan,
)

def main():

    requirement_file = (
        Path(__file__).parent
        / "requirements"
        / "cloud_resource_manager.md"
    )

    requirement_document = requirement_file.read_text(
        encoding="utf-8"
    )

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

    # Step 4: Clarification
    final_state = run_clarification(
        requirement_analysis=analysis.model_dump(),
        semantic_validation=semantic_result.model_dump(),
    )
    print("\n========== CLARIFICATION RESPONSES ==========\n")
    print(final_state["clarification_responses"])

    # Step 5: Generate Architecture
    architecture = generate_architecture(
        requirement_analysis=analysis.model_dump(),
        clarification_responses=final_state.get(
            "clarification_responses", {}
        ),
    )

    print("\n========== SOFTWARE ARCHITECTURE ==========\n")

    print(architecture.model_dump_json(indent=2))

    # Step 6: Architecture Review
    review_result = review_architecture(
        requirement_analysis=analysis,
        architecture=architecture,
    )
    print("\n========== ARCHITECTURE TRACEABILITY ==========\n")
    for issue in review_result["traceability_issues"]:
        print("-", issue)
    print("\n========== ARCHITECTURE REVIEW ==========\n")
    print(
        review_result["architecture_review"].model_dump_json(
            indent=2
        )
    )

    # Step 7: Human architecture approval

    approval_result = approve_architecture(
        architecture,
        review_result["architecture_review"],
    )

    if approval_result["approval_status"] != "approve":
        print("\nArchitecture was not approved.")
        print("Reason:", approval_result["human_feedback"])
        return


    # Step 8: Generate implementation plan

    plan, plan_issues = generate_implementation_plan(
        analysis,
        architecture,
    )

    print("\n========== IMPLEMENTATION PLAN ==========\n")

    print(plan.model_dump_json(indent=2))


    # Step 9: Validate implementation plan

    print("\n========== PLAN VALIDATION ==========\n")

    if plan_issues:
        for issue in plan_issues:
            print("-", issue)
    else:
        print("Implementation plan passed validation.")


if __name__ == "__main__":
    main()

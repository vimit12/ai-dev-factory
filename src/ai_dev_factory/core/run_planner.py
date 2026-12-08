from ai_dev_factory.chains.implementation_planning import (
    get_implementation_planning_chain,
)
from ai_dev_factory.chains.plan_validation import (
    validate_implementation_plan,
)


def generate_implementation_plan(
    requirement_analysis,
    architecture,
):
    plan = get_implementation_planning_chain().invoke({
        "requirement_analysis": (
            requirement_analysis.model_dump_json(indent=2)
        ),
        "architecture": architecture.model_dump_json(indent=2),
    })

    validation_issues = validate_implementation_plan(
        plan,
        requirement_analysis,
    )

    return plan, validation_issues

from collections import Counter

from ai_dev_factory.schemas.implementation_plan import (
    ImplementationPlan,
)
from ai_dev_factory.schemas.requirements import (
    RequirementAnalysis,
)


def validate_implementation_plan(
    plan: ImplementationPlan,
    analysis: RequirementAnalysis,
) -> list[str]:

    issues = []

    task_ids = [task.task_id for task in plan.tasks]

    # 1. Duplicate task IDs
    counts = Counter(task_ids)

    for task_id, count in counts.items():
        if count > 1:
            issues.append(f"Duplicate task ID: {task_id}")

    valid_task_ids = set(task_ids)

    # 2. Validate dependencies
    for task in plan.tasks:
        for dependency in task.dependencies:

            if dependency not in valid_task_ids:
                issues.append(
                    f"{task.task_id} has invalid dependency: {dependency}"
                )

            if dependency == task.task_id:
                issues.append(
                    f"{task.task_id} cannot depend on itself."
                )

    # 3. Detect circular dependencies
    graph = {
        task.task_id: task.dependencies
        for task in plan.tasks
    }

    visited = set()
    active = set()

    def has_cycle(task_id):

        if task_id in active:
            return True

        if task_id in visited:
            return False

        active.add(task_id)

        for dependency in graph.get(task_id, []):

            if dependency not in valid_task_ids:
                continue

            if has_cycle(dependency):
                return True

        active.remove(task_id)
        visited.add(task_id)

        return False

    for task_id in graph:

        if has_cycle(task_id):
            issues.append("Circular task dependency detected.")
            break

    # 4. Requirement traceability (FR, NFR, and BR are all valid references)
    required_ids = {
        requirement.id
        for requirement in (
            analysis.functional_requirements
            + analysis.non_functional_requirements
        )
    }
    business_rule_ids = {rule.id for rule in analysis.business_rules}
    valid_requirement_ids = required_ids | business_rule_ids

    covered_requirements = set()

    for task in plan.tasks:

        for requirement_id in task.related_requirement_ids:

            if requirement_id not in valid_requirement_ids:
                issues.append(
                    f"{task.task_id} references invalid requirement "
                    f"{requirement_id}"
                )

            covered_requirements.add(requirement_id)

    missing_requirements = (
        required_ids - covered_requirements
    )

    for requirement_id in missing_requirements:
        issues.append(
            f"No implementation task covers {requirement_id}"
        )

    return issues

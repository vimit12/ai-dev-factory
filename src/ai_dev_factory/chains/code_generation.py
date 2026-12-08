from langchain_core.prompts import ChatPromptTemplate

from ai_dev_factory.models.llm import get_llm
from ai_dev_factory.schemas.code_generation import CodeGenerationResult

CODEGEN_SYSTEM_PROMPT = """You are a senior software engineer implementing a validated software engineering task.

Rules:
1. Return complete, working, production-quality file contents for the task's target files.
2. Never emit placeholders, `TODO`, `pass` stubs, or `NotImplementedError`.
3. If any requirement or architectural detail is ambiguous or underspecified, DO NOT stop or refuse:
   - Make a sensible, conservative engineering assumption that makes the code work cleanly out of the box.
   - Record every assumption explicitly in `assumptions_applied`.
4. Keep imports, function names, types, CLI flags, and behavior 100% consistent with files already generated in the workspace.
5. Write self-contained unit tests (using mocks/patches for external services like AWS/boto3 or HTTP APIs) so `pytest` passes completely offline with zero live credentials.
6. Use only relative POSIX file paths (never absolute paths or `..`).
7. Never hardcode real or example secret credentials or session tokens."""

CODEGEN_HUMAN_PROMPT = """Implement the following task in full.

REQUIREMENT ANALYSIS:
{requirement_analysis}

APPROVED ARCHITECTURE:
{architecture}

IMPLEMENTATION PLAN SUMMARY & ASSUMPTIONS:
{plan_context}

CURRENT TASK:
{current_task}

EXISTING GENERATED FILES IN WORKSPACE:
{existing_files}

ASSUMPTIONS ALREADY APPLIED:
{prior_assumptions}"""

REPAIR_SYSTEM_PROMPT = """You are a senior software engineer fixing failing tests or syntax/import errors in a generated codebase.

Rules:
1. Inspect the failure output and existing generated files carefully.
2. Return updated, complete file contents for every file that needs changes so syntax checks and `pytest` pass completely.
3. Preserve all requirement behavior and keep tests offline-safe using mocks where external APIs are involved.
4. Record any new or clarified assumptions in `assumptions_applied`.
5. Never emit placeholders, `TODO`, or hardcoded secrets."""

REPAIR_HUMAN_PROMPT = """Fix the failing generated project.

REQUIREMENT ANALYSIS:
{requirement_analysis}

APPROVED ARCHITECTURE:
{architecture}

CURRENT GENERATED FILES:
{existing_files}

ASSUMPTIONS APPLIED:
{prior_assumptions}

TEST / VERIFICATION FAILURE OUTPUT:
{failure_output}"""


def get_code_generation_chain():
    structured_llm = get_llm().with_structured_output(CodeGenerationResult)
    prompt = ChatPromptTemplate.from_messages([
        ("system", CODEGEN_SYSTEM_PROMPT),
        ("human", CODEGEN_HUMAN_PROMPT),
    ])
    return prompt | structured_llm


def get_code_repair_chain():
    structured_llm = get_llm().with_structured_output(CodeGenerationResult)
    prompt = ChatPromptTemplate.from_messages([
        ("system", REPAIR_SYSTEM_PROMPT),
        ("human", REPAIR_HUMAN_PROMPT),
    ])
    return prompt | structured_llm

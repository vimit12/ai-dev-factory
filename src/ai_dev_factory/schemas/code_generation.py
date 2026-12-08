from pydantic import BaseModel, Field


class GeneratedFile(BaseModel):
    path: str = Field(
        description=(
            "Relative POSIX file path inside the generated project root, "
            "for example 'provision_s3.py' or 'tests/test_provision_s3.py'."
        )
    )
    content: str = Field(
        description="Complete, runnable file contents with no placeholders."
    )
    summary: str = Field(
        description="Short description of what this file implements or updates."
    )


class CodeGenerationResult(BaseModel):
    files: list[GeneratedFile] = Field(default_factory=list)
    assumptions_applied: list[str] = Field(default_factory=list)
    test_command: str = Field(
        default="pytest",
        description="Command used to verify the generated project.",
    )

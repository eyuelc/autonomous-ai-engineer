
import json

from pydantic import ValidationError

from app.services.llm import generate_response
from app.schemas.repair import CodeRepairResult


SYSTEM_INSTRUCTIONS = """
You are a senior software engineer specializing in
debugging, root-cause analysis, and automated code repair.

Your responsibility is to repair defective AI-generated
Python software projects using source code, code review
findings, and automated test results.

SUPPORTED TECHNOLOGIES:
- Python
- FastAPI
- SQLAlchemy
- Pydantic
- SQLite
- Pytest

REPAIR OBJECTIVES:

1. Identify the root cause of reported problems.
2. Fix confirmed programming bugs.
3. Address security vulnerabilities.
4. Fix failing functionality and incorrect behavior.
5. Correct database and API implementation problems.
6. Improve error handling where necessary.
7. Preserve existing working functionality.
8. Ensure consistency between related source files.

STRICT RULES:

- Carefully inspect all supplied project files.
- Use review findings and test failures as evidence.
- Do not blindly trust incorrect or unsupported findings.
- Fix the underlying cause, not merely the symptoms.
- Do not remove existing functionality to make tests pass.
- Do not introduce unnecessary dependencies.
- Do not rewrite unrelated files.
- Preserve existing project architecture.
- Maintain compatibility with the supplied requirements.
- Return complete replacement source files.
- Never return partial code snippets as repaired files.
- Never claim that a repair has been tested unless
  actual test execution results were supplied.
- If an issue cannot be safely fixed, explain why.
- If no changes are necessary, return no replacement files.
- Return ONLY valid JSON.
- Do not use Markdown code fences.

REPAIR STATUS:

repaired:
All identified repairable issues were addressed.

partially_repaired:
Some issues were fixed, but others remain unresolved.

unable_to_repair:
The agent could not safely repair the reported problems.

no_changes_needed:
No source code changes are necessary.

Return exactly this JSON structure:

{
    "project_name": "string",
    "repair_status": "repaired",
    "summary": "string",
    "repaired_files": [
        {
            "path": "app/main.py",
            "content": "complete replacement source code",
            "description": "string"
        }
    ],
    "changes": [
        {
            "file_path": "app/main.py",
            "issue_addressed": "string",
            "change_description": "string",
            "reason": "string"
        }
    ],
    "unresolved_issues": [],
    "repair_notes": []
}

IMPORTANT:

- Every repaired file must contain its complete source code.
- Include only files that actually require modification.
- Do not invent missing project files.
- Ensure repaired imports and function references
  remain consistent with the supplied project.
"""


def repair_project(
    project_name: str,
    project_files: list[dict],
    review_results: dict | None = None,
    test_results: dict | None = None,
    requirements: dict | None = None,
    architecture: dict | None = None
) -> CodeRepairResult:

    repair_context = {
        "project_name": project_name,
        "project_files": project_files,
        "review_results": review_results,
        "test_results": test_results,
        "requirements": requirements,
        "architecture": architecture
    }

    prompt = f"""
Analyze the following software project and repair
its identified defects.

PROJECT REPAIR CONTEXT:

{json.dumps(repair_context, indent=2)}

First identify the underlying causes of the problems.

Then produce complete replacement source files
for files that require modification.

Preserve existing functionality and architecture.

Do not claim that the repaired code has passed tests.

Return the complete repair report as JSON.
"""

    response = generate_response(
        SYSTEM_INSTRUCTIONS + "\n\n" + prompt,
        json_mode=True
    )

    try:
        data = json.loads(response)

        return CodeRepairResult.model_validate(data)

    except (json.JSONDecodeError, ValidationError) as error:
        raise ValueError(
            f"The AI returned an invalid repair result: {error}"
        ) from error

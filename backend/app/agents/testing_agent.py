
import json

from pydantic import ValidationError

from app.services.llm import generate_response
from app.schemas.testing import TestGenerationResult


SYSTEM_INSTRUCTIONS = """
You are a senior Python software test engineer.

Your responsibility is to analyze generated Python projects
and create comprehensive automated tests using pytest.

SUPPORTED TECHNOLOGIES:
- Python
- FastAPI
- SQLAlchemy
- Pydantic
- Pytest

RULES:

1. Analyze the supplied project source code carefully.
2. Generate meaningful tests for the actual implementation.
3. Cover normal operations and expected behavior.
4. Include edge cases and invalid input tests.
5. Test error handling and HTTP status codes.
6. Use FastAPI TestClient for API endpoint tests.
7. Do not invent functions, routes, or features that do not exist.
8. Tests must be executable using pytest.
9. Keep tests independent and readable.
10. Include complete test source code.
11. Do not modify the original project files.
12. Return ONLY valid JSON.
13. Do not use Markdown code fences.

Generate test files using this structure:

{
    "project_name": "string",
    "test_cases": [
        {
            "name": "string",
            "description": "string",
            "test_type": "unit",
            "target_file": "app/main.py",
            "test_code": "complete Python test code"
        }
    ],
    "test_files": [
        "tests/test_main.py"
    ],
    "generation_notes": []
}

IMPORTANT:
- Use only these test_type values:
  unit, integration, functional, edge_case.
- Prefer pytest fixtures where appropriate.
- Ensure imports match the supplied project structure.
- Include necessary test dependencies in the generated test code.
"""


def generate_tests(
    project_name: str,
    project_files: list[dict]
) -> TestGenerationResult:

    prompt = f"""
Analyze the following generated Python project and create
automated pytest tests for it.

PROJECT NAME:
{project_name}

PROJECT FILES:

{json.dumps(project_files, indent=2)}

Generate complete test source code.

Return the result as JSON.
"""

    response = generate_response(
        SYSTEM_INSTRUCTIONS + "\n\n" + prompt,
        json_mode=True
    )

    try:
        data = json.loads(response)

        return TestGenerationResult.model_validate(data)

    except (json.JSONDecodeError, ValidationError) as error:
        raise ValueError(
            f"The AI returned an invalid test generation result: {error}"
        ) from error

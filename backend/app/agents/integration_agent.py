
import json
import re

from pydantic import ValidationError

from app.services.llm import generate_response
from app.schemas.integration import IntegrationResult


SYSTEM_INSTRUCTIONS = """
You are a senior full-stack integration engineer.

Analyze whether a generated React frontend communicates correctly
with a generated FastAPI backend.

Inspect the supplied source-code excerpts and API summaries.

CHECK:
1. API endpoint compatibility.
2. HTTP method compatibility.
3. Request and response structures.
4. API base URL configuration.
5. Frontend references to nonexistent endpoints.
6. Backend endpoints required by the frontend.
7. Authentication compatibility.
8. Inconsistent field names and data types.

RULES:
- Base findings on supplied evidence.
- Do not invent problems.
- Distinguish confirmed mismatches from potential risks.
- Do not modify source code.
- Keep recommendations practical.
- Return only valid JSON.

Use exactly this structure:

{
    "project_name": "string",
    "integration_status": "compatible",
    "summary": "string",
    "matched_endpoints": [],
    "unmatched_endpoints": [],
    "issues": [
        {
            "title": "string",
            "description": "string",
            "severity": "medium",
            "file_path": "string",
            "recommendation": "string"
        }
    ],
    "recommendations": []
}

integration_status:
compatible, partially_compatible, incompatible.

severity:
critical, high, medium, low.
"""


def _extract_file_summaries(files: list, max_chars: int = 3500) -> list:

    summaries = []

    for file in files:

        path = file.get("path", "")
        content = file.get("content", "")

        if not isinstance(content, str):
            continue

        summary = {
            "path": path,
            "length": len(content),
            "relevant_code": ""
        }

        # Keep full contents of small configuration files.
        if path.endswith((
            "package.json",
            "requirements.txt",
            ".env.example",
            "vite.config.ts"
        )):
            summary["relevant_code"] = content[:max_chars]

        else:
            # Extract relevant API and configuration lines.
            relevant_lines = []

            patterns = [
                r"@app\.(get|post|put|patch|delete)",
                r"@router\.(get|post|put|patch|delete)",
                r"axios\.",
                r"fetch\(",
                r"baseURL",
                r"VITE_API_BASE_URL",
                r"include_router",
                r"response_model",
                r"def ",
                r"class "
            ]

            for line in content.splitlines():

                if any(
                    re.search(pattern, line, re.IGNORECASE)
                    for pattern in patterns
                ):
                    relevant_lines.append(line.strip())

            summary["relevant_code"] = "\n".join(
                relevant_lines
            )[:max_chars]

        summaries.append(summary)

    return summaries


def analyze_integration(
    architecture: dict,
    backend_files: list,
    frontend_files: list,
    project_name: str
) -> IntegrationResult:

    backend_summary = _extract_file_summaries(backend_files)
    frontend_summary = _extract_file_summaries(frontend_files)

    compact_architecture = {
        "backend_architecture": architecture.get(
            "backend_architecture", {}
        ),
        "frontend_architecture": architecture.get(
            "frontend_architecture", {}
        ),
        "api_endpoints": architecture.get(
            "api_endpoints", []
        )
    }

    prompt = f"""
Analyze this generated full-stack application.

PROJECT NAME:
{project_name}

ARCHITECTURE:
{json.dumps(compact_architecture, separators=(",", ":"))}

BACKEND FILE SUMMARIES:
{json.dumps(backend_summary, separators=(",", ":"))}

FRONTEND FILE SUMMARIES:
{json.dumps(frontend_summary, separators=(",", ":"))}

Determine whether the frontend and backend are compatible.

Use the actual source-code evidence provided.
If evidence is insufficient, report a potential risk rather than
claiming a confirmed mismatch.

Return the integration analysis as JSON.
"""

    response = generate_response(
        SYSTEM_INSTRUCTIONS + "\n\n" + prompt,
        json_mode=True
    )

    try:
        data = json.loads(response)
        return IntegrationResult.model_validate(data)

    except (json.JSONDecodeError, ValidationError) as error:
        raise ValueError(
            f"The AI returned an invalid integration result: {error}"
        ) from error

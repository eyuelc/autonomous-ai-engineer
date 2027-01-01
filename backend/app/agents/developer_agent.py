
import json
import re

from pathlib import PurePosixPath

from pydantic import ValidationError

from app.services.llm import generate_response
from app.schemas.code import CodeGenerationResult, GeneratedFile


MAX_BACKEND_FILES = 16


SYSTEM_INSTRUCTIONS = """
You are a senior Python backend engineer.

Generate functional backend applications using:
- Python
- FastAPI
- SQLite
- SQLAlchemy
- Pydantic
- Pytest

RULES:
1. Follow the supplied architecture.
2. Generate real, executable Python code.
3. Use clean, modular architecture.
4. Include database models and API routes when required.
5. Include input validation and error handling.
6. Include requirements.txt.
7. Do not generate frontend or Docker code.
8. Never hardcode API keys or passwords.
9. Keep implementation reasonably small.
10. All imports must reference existing files.
11. Generate complete source code, not placeholders.
12. Do not use Markdown code fences.
"""


def _clean_code(content: str) -> str:
    content = content.strip()

    content = re.sub(
        r"^```(?:python|text|txt)?\s*",
        "",
        content,
        flags=re.IGNORECASE
    )

    content = re.sub(r"\s*```$", "", content)

    return content.strip()


def _validate_backend_path(path: str) -> str:
    path = path.replace("\\", "/")
    relative_path = PurePosixPath(path)

    allowed = (
        path.startswith("app/")
        or path.startswith("tests/")
        or path == "requirements.txt"
    )

    if (
        relative_path.is_absolute()
        or ".." in relative_path.parts
        or not allowed
    ):
        raise ValueError(f"Unsafe backend file path: {path}")

    return path


def _compact_architecture(architecture: dict) -> dict:
    """
    Keep only the architecture information needed
    for backend generation.
    """

    return {
        "project_name": architecture.get("project_name", ""),
        "system_overview": architecture.get("system_overview", ""),
        "backend_architecture": architecture.get(
            "backend_architecture", {}
        ),
        "application_modules": architecture.get(
            "application_modules", []
        ),
        "database_entities": architecture.get(
            "database_entities", []
        ),
        "api_endpoints": architecture.get(
            "api_endpoints", []
        ),
        "security_considerations": architecture.get(
            "security_considerations", []
        )
    }


def generate_project(architecture: dict) -> CodeGenerationResult:

    # Remove irrelevant frontend and general architecture details.
    compact_architecture = _compact_architecture(architecture)

    architecture_context = json.dumps(
        compact_architecture,
        separators=(",", ":")
    )

    # STEP 1: Generate a compact file manifest.

    manifest_prompt = f"""
Design a compact Python FastAPI backend project.

BACKEND ARCHITECTURE:
{architecture_context}

Return a JSON object with exactly this structure:

{{
    "project_name": "string",
    "files": [
        {{
            "path": "app/main.py",
            "description": "Application entry point"
        }},
        {{
            "path": "requirements.txt",
            "description": "Python dependencies"
        }}
    ],
    "dependencies": [
        "fastapi",
        "uvicorn",
        "sqlalchemy"
    ],
    "generation_notes": []
}}

REQUIREMENTS:

- Return no more than {MAX_BACKEND_FILES} files.
- Application source files must be inside app/.
- Automated test files may be inside tests/.
- Include tests only when useful.
- Include app/main.py.
- Include requirements.txt at the project root.
- Include database and model files when required.
- Include route files when required.
- Include schemas and CRUD files when appropriate.
- Avoid unnecessary files.
- Ensure imports can be satisfied by generated files.
- Do not include frontend or Docker files.
- Return only valid JSON.
"""

    manifest_response = generate_response(
        SYSTEM_INSTRUCTIONS + "\n\n" + manifest_prompt,
        json_mode=True
    )

    try:
        manifest = json.loads(manifest_response)

    except json.JSONDecodeError as error:
        raise ValueError(
            f"Backend file manifest was invalid JSON: {error}. "
            f"Response: {manifest_response[:1000]}"
        ) from error

    if not isinstance(manifest, dict) or "files" not in manifest:
        raise ValueError(
            "Backend agent returned an invalid file manifest."
        )

    file_specs = manifest["files"]

    if not isinstance(file_specs, list) or not file_specs:
        raise ValueError("Backend agent returned no files.")

    if len(file_specs) > MAX_BACKEND_FILES:
        raise ValueError(
            f"Backend agent exceeded the {MAX_BACKEND_FILES}-file limit."
        )

    # STEP 2: Validate file paths.

    validated_specs = []
    seen_paths = set()

    for spec in file_specs:

        if not isinstance(spec, dict) or not spec.get("path"):
            raise ValueError("Invalid backend file specification.")

        path = _validate_backend_path(spec["path"])

        if path in seen_paths:
            raise ValueError(f"Duplicate backend file path: {path}")

        seen_paths.add(path)

        validated_specs.append({
            "path": path,
            "description": spec.get("description", "")
        })

    # Always ensure requirements.txt exists.
    # Do not rely on the AI to include it in the manifest.

    if "requirements.txt" not in seen_paths:
        validated_specs.append({
            "path": "requirements.txt",
            "description": "Python project dependencies"
        })
        seen_paths.add("requirements.txt")


    # app/main.py is essential and must be generated by the AI.
    if "app/main.py" not in seen_paths:
        raise ValueError(
            "Backend manifest is missing required file: app/main.py"
        )

    # STEP 3: Generate each file separately.

    generated_files = []

    for spec in validated_specs:

        file_path = spec["path"]

        if file_path == "requirements.txt":
            file_instructions = """
Generate a plain-text requirements.txt file.
Include only the Python dependencies needed by this project.
Use one package per line with no Python code or explanations.
"""
        else:
            file_instructions = """
Generate complete, executable Python source code.
Use appropriate imports and follow the backend architecture.
"""

        file_prompt = f"""
Generate the complete contents of this backend file.

BACKEND ARCHITECTURE:
{architecture_context}

FILE PATH:
{file_path}

FILE DESCRIPTION:
{spec["description"]}

DEPENDENCIES:
{json.dumps(manifest.get("dependencies", []))}

{file_instructions}

RULES:
- Generate only this file's contents.
- Do not return JSON.
- Do not use Markdown code fences.
- Do not explain the code.
- Keep imports consistent with the project files.
- Implement relevant API functionality.
- Do not invent unrelated features.
- Never include hardcoded secrets.
"""

        content = generate_response(
            SYSTEM_INSTRUCTIONS + "\n\n" + file_prompt,
            json_mode=False
        )

        content = _clean_code(content)

        if not content:
            raise ValueError(
                f"Backend generation returned empty content for {file_path}"
            )

        generated_files.append(
            GeneratedFile(
                path=file_path,
                content=content,
                description=spec["description"]
            )
        )

    # STEP 4: Validate the complete result.

    result = {
        "project_name": manifest.get(
            "project_name",
            "generated_backend"
        ),
        "project_structure": [
            file.path for file in generated_files
        ],
        "files": [
            file.model_dump() for file in generated_files
        ],
        "dependencies": manifest.get("dependencies", []),
        "generation_notes": manifest.get("generation_notes", [])
    }

    try:
        return CodeGenerationResult.model_validate(result)

    except ValidationError as error:
        raise ValueError(
            f"Backend generation result validation failed: {error}"
        ) from error

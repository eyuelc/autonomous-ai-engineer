
import json
import re

from pathlib import PurePosixPath

from pydantic import ValidationError

from app.services.llm import generate_response
from app.schemas.code import CodeGenerationResult, GeneratedFile
from app.services.frontend_validator import validate_frontend


MAX_FRONTEND_FILES = 12
MAX_FRONTEND_REPAIR_ATTEMPTS = 2
MAX_MANIFEST_ATTEMPTS = 2
MAX_FILE_GENERATION_ATTEMPTS = 3

REQUIRED_FRONTEND_FILES = {
    "frontend/package.json",
    "frontend/index.html",
    "frontend/vite.config.ts",
    "frontend/tsconfig.json",
    "frontend/src/main.tsx",
    "frontend/src/App.tsx",
    "frontend/src/index.css",
}


SYSTEM_INSTRUCTIONS = """
You are a senior React and TypeScript frontend engineer.

Generate compact, functional React applications using:
- React
- TypeScript
- Vite
- Tailwind CSS
- Axios
- React Router when navigation is needed
- Lucide React when icons are needed

RULES:
1. Generate real, executable application code.
2. Use Vite with React and TypeScript.
3. Use src/main.tsx as the application entry point.
4. Use src/App.tsx as the root component.
5. Use src/index.css for global styles.
6. Use Axios for backend API communication.
7. Use VITE_API_BASE_URL for the backend URL.
8. Follow the supplied API endpoints.
9. Never invent backend endpoints.
10. Never generate backend code.
11. Never hardcode secrets.
12. Implement loading and error states.
13. Use responsive layouts.
14. Ensure imports reference files that actually exist.
15. Generate complete source code, not placeholders.
16. Do not use Markdown code fences.
"""


def _clean_code(content: str) -> str:
    content = content.strip()

    content = re.sub(
        r"^```(?:typescript|tsx|javascript|jsx|css|json|html)?\s*",
        "",
        content,
        flags=re.IGNORECASE
    )

    content = re.sub(r"\s*```$", "", content)

    return content.strip()


def _validate_frontend_path(path: str) -> str:
    if not isinstance(path, str) or not path.strip():
        raise ValueError("Frontend file path must be a non-empty string.")

    path = path.replace("\\", "/").strip()
    relative_path = PurePosixPath(path)

    if (
        relative_path.is_absolute()
        or ".." in relative_path.parts
        or "." in relative_path.parts
        or not path.startswith("frontend/")
    ):
        raise ValueError(f"Unsafe frontend file path: {path}")

    return path


def _compact_architecture(architecture: dict) -> dict:
    """
    Keep only information needed by the frontend generator.
    """

    frontend = architecture.get("frontend_architecture", {})

    if not isinstance(frontend, dict):
        frontend = {}

    raw_modules = architecture.get("application_modules", [])
    if not isinstance(raw_modules, list):
        raw_modules = []

    raw_endpoints = architecture.get("api_endpoints", [])
    if not isinstance(raw_endpoints, list):
        raw_endpoints = []

    raw_pages = frontend.get("pages", [])
    if not isinstance(raw_pages, list):
        raw_pages = []

    raw_components = frontend.get("components", [])
    if not isinstance(raw_components, list):
        raw_components = []

    modules = []

    for module in raw_modules[:5]:
        if not isinstance(module, dict):
            continue

        responsibilities = module.get("responsibilities", [])
        if not isinstance(responsibilities, list):
            responsibilities = []

        modules.append({
            "name": str(module.get("name", ""))[:100],
            "description": str(module.get("description", ""))[:200],
            "responsibilities": [
                str(item)[:120]
                for item in responsibilities[:3]
            ]
        })

    endpoints = []

    for endpoint in raw_endpoints[:12]:
        if not isinstance(endpoint, dict):
            continue

        endpoints.append({
            "method": str(endpoint.get("method", "")),
            "path": str(endpoint.get("path", "")),
            "description": str(endpoint.get("description", ""))[:160],
            "authentication_required": endpoint.get(
                "authentication_required", False
            )
        })

    return {
        "project_name": str(
            architecture.get("project_name", "")
        )[:100],

        "system_overview": str(
            architecture.get("system_overview", "")
        )[:500],

        "frontend_architecture": {
            "framework": str(frontend.get("framework", ""))[:100],
            "language": str(frontend.get("language", ""))[:100],
            "styling": str(frontend.get("styling", ""))[:100],
            "state_management": str(
                frontend.get("state_management", "")
            )[:150],
            "api_integration": str(
                frontend.get("api_integration", "")
            )[:150],
            "pages": [str(item)[:100] for item in raw_pages[:4]],
            "components": [
                str(item)[:100] for item in raw_components[:8]
            ]
        },

        "application_modules": modules,
        "api_endpoints": endpoints
    }


def _request_frontend_manifest(architecture_context: str) -> dict:
    """
    Request a compact manifest and retry if the model violates
    the file limit or omits required project files.
    """

    correction = ""

    for attempt in range(MAX_MANIFEST_ATTEMPTS):

        manifest_prompt = f"""
Design a compact React, TypeScript and Vite frontend project.

PROJECT ARCHITECTURE:
{architecture_context}

The project MUST contain these exact required paths:

{json.dumps(sorted(REQUIRED_FRONTEND_FILES), indent=2)}

Return a JSON object with this structure:

{{
    "project_name": "string",
    "files": [
        {{
            "path": "frontend/src/App.tsx",
            "description": "Application root component"
        }}
    ],
    "dependencies": [
        "react",
        "react-dom",
        "axios"
    ],
    "generation_notes": []
}}

STRICT REQUIREMENTS:

- Return no more than {MAX_FRONTEND_FILES} files TOTAL.
- Include every required path listed above.
- Use frontend/src/main.tsx as the ONLY application entry point.
- index.html must reference /src/main.tsx.
- Do not create src/index.tsx or src/index.jsx.
- Put the application UI and small components in src/App.tsx.
- Add separate page or component files only when necessary.
- Do not create authentication unless the requirements need it.
- Do not create unnecessary context, utility, hook or test files.
- Use one API service file only when necessary.
- Every path must start with frontend/.
- Do not include backend files.
- Every generated file must be included in the files array.
- Return only valid JSON.

{correction}
"""

        response = generate_response(
            manifest_prompt,
            json_mode=True,
            max_tokens=2048
        )

        try:
            manifest = json.loads(response)
        except json.JSONDecodeError as error:
            raise ValueError(
                f"Frontend manifest returned invalid JSON: {error}"
            ) from error

        if not isinstance(manifest, dict):
            raise ValueError("Frontend manifest must be a JSON object.")

        file_specs = manifest.get("files")

        if not isinstance(file_specs, list) or not file_specs:
            raise ValueError("Frontend manifest contains no files.")

        paths = []

        for spec in file_specs:
            if not isinstance(spec, dict) or not spec.get("path"):
                raise ValueError(
                    "Frontend manifest contains an invalid file specification."
                )

            paths.append(_validate_frontend_path(spec["path"]))

        missing_required = REQUIRED_FRONTEND_FILES - set(paths)
        too_many = len(paths) > MAX_FRONTEND_FILES
        duplicates = len(paths) != len(set(paths))

        if not too_many and not missing_required and not duplicates:
            return manifest

        print(
            "[FRONTEND MANIFEST] Invalid manifest. "
            f"Attempt {attempt + 1}/{MAX_MANIFEST_ATTEMPTS}. "
            f"File count: {len(paths)}. "
            f"Missing required files: {sorted(missing_required)}. "
            f"Duplicate paths: {duplicates}."
        )

        correction = f"""
YOUR PREVIOUS MANIFEST WAS INVALID.

Previous file count: {len(paths)}
Maximum allowed: {MAX_FRONTEND_FILES}
Missing required files: {json.dumps(sorted(missing_required))}
Duplicate paths: {duplicates}

Generate a corrected manifest.
Do not exceed the file limit.
Do not omit required files.
Do not duplicate paths.
Return only the corrected JSON object.
"""

    raise ValueError(
        "Frontend manifest remained invalid after "
        f"{MAX_MANIFEST_ATTEMPTS} attempts. "
        "The project was not generated."
    )


def _generate_frontend_file(file_path: str, file_prompt: str) -> str:
    """
    Generate one frontend file with bounded retries.
    """

    last_error = None

    for attempt in range(MAX_FILE_GENERATION_ATTEMPTS):

        try:
            content = generate_response(
                SYSTEM_INSTRUCTIONS + "\n\n" + file_prompt,
                json_mode=False,
                max_tokens=2048
            )

            content = _clean_code(content)

            if content:
                return content

            last_error = "Groq returned empty content."

        except Exception as error:
            last_error = str(error)

            # Do not waste additional requests on quota or prompt errors.
            error_lower = last_error.lower()

            if (
                "429" in error_lower
                or "rate_limit" in error_lower
                or "rate limit" in error_lower
                or "prompt is too large" in error_lower
            ):
                raise ValueError(
                    f"Cannot generate {file_path}: {last_error}"
                ) from error

        print(
            f"[FRONTEND GENERATION] Failed for {file_path}. "
            f"Attempt {attempt + 1}/{MAX_FILE_GENERATION_ATTEMPTS}: "
            f"{last_error}"
        )

    raise ValueError(
        f"Could not generate {file_path} after "
        f"{MAX_FILE_GENERATION_ATTEMPTS} attempts. "
        f"Last error: {last_error}"
    )


def _repair_frontend_files(project, validation_errors):
    """
    Repair structural problems.

    The repair agent may modify existing files or create missing
    frontend files, but it cannot exceed the project file limit.
    """

    files_by_path = {
        file.path: file
        for file in project.files
    }

    error_report = "\n".join(
        f"- {error}" for error in validation_errors
    )

    relevant_paths = {
        error.split(":", 1)[0].strip()
        for error in validation_errors
        if ":" in error
    }

    core_paths = {
        "frontend/package.json",
        "frontend/index.html",
        "frontend/vite.config.ts",
        "frontend/tsconfig.json",
        "frontend/src/main.tsx",
        "frontend/src/App.tsx",
        "frontend/src/index.css"
    }

    selected_files = [
        file for file in project.files
        if file.path in relevant_paths or file.path in core_paths
    ]

    # Keep the repair request bounded.
    selected_files = selected_files[:6]

    file_context = "\n\n".join(
        f"FILE: {file.path}\n"
        f"CONTENT:\n{file.content[:1200]}"
        for file in selected_files
    )

    repair_prompt = f"""
You are a senior React and TypeScript debugging engineer.

The generated frontend failed structural validation.

VALIDATION ERRORS:
{error_report}

RELEVANT EXISTING FILES:
{file_context}

YOUR TASK:

1. Fix every reported validation error.
2. Fix incorrect import paths and exports.
3. Ensure imported files exist.
4. If an imported local file is missing, create it.
5. Ensure package.json declares all external dependencies.
6. Preserve existing application functionality.
7. Do not invent backend API endpoints.
8. Keep the Vite entry point at src/main.tsx.
9. Ensure index.html references /src/main.tsx.
10. Do not create duplicate files.
11. Do not exceed {MAX_FRONTEND_FILES} total project files.

Return ONLY valid JSON:

{{
    "files": [
        {{
            "path": "frontend/src/App.tsx",
            "content": "complete corrected file content"
        }}
    ]
}}

IMPORTANT:
- Return complete file contents.
- Return only files that need changes or need to be created.
- Every path must start with frontend/.
- Do not return unchanged files.
- Do not use Markdown code fences.
"""

    response = generate_response(
        repair_prompt,
        json_mode=True,
        max_tokens=2048
    )

    try:
        repair_data = json.loads(response)
    except json.JSONDecodeError as error:
        raise ValueError(
            f"Frontend repair returned invalid JSON: {error}"
        ) from error

    if not isinstance(repair_data, dict):
        raise ValueError(
            "Frontend repair response must be a JSON object."
        )

    repaired_files = repair_data.get("files")

    if not isinstance(repaired_files, list) or not repaired_files:
        raise ValueError(
            "Frontend repair returned no corrected files."
        )

    updated_files = dict(files_by_path)
    seen_paths = set()

    for item in repaired_files:

        if not isinstance(item, dict):
            raise ValueError(
                "Invalid file in frontend repair response."
            )

        path = _validate_frontend_path(item.get("path", ""))

        if path in seen_paths:
            raise ValueError(f"Duplicate repaired file: {path}")

        seen_paths.add(path)

        content = item.get("content")

        if not isinstance(content, str) or not content.strip():
            raise ValueError(
                f"Repair returned empty content for {path}"
            )

        original_file = files_by_path.get(path)

        description = (
            original_file.description
            if original_file
            else "File created by frontend repair agent"
        )

        updated_files[path] = GeneratedFile(
            path=path,
            content=_clean_code(content),
            description=description
        )

    if len(updated_files) > MAX_FRONTEND_FILES:
        raise ValueError(
            "Frontend repair would exceed the "
            f"{MAX_FRONTEND_FILES}-file limit."
        )

    project_data = project.model_dump()

    project_data["files"] = [
        file.model_dump()
        for file in updated_files.values()
    ]

    project_data["project_structure"] = list(updated_files.keys())

    return CodeGenerationResult.model_validate(project_data)


def generate_frontend(architecture: dict) -> CodeGenerationResult:
    """
    Generate, validate and repair a compact frontend project.
    """

    # STEP 1: Compact the architecture.

    compact_architecture = _compact_architecture(architecture)

    architecture_context = json.dumps(
        compact_architecture,
        separators=(",", ":")
    )

    # STEP 2: Generate and validate the manifest.

    manifest = _request_frontend_manifest(architecture_context)

    file_specs = manifest["files"]

    validated_specs = []
    seen_paths = set()

    for spec in file_specs:

        path = _validate_frontend_path(spec["path"])

        if path in seen_paths:
            raise ValueError(
                f"Duplicate frontend file path: {path}"
            )

        seen_paths.add(path)

        validated_specs.append({
            "path": path,
            "description": str(spec.get("description", ""))[:300]
        })

    # STEP 3: Generate all frontend files.

    generated_files = []

    for spec in validated_specs:

        file_path = spec["path"]

        file_prompt = f"""
Generate the complete contents of this frontend file.

PROJECT ARCHITECTURE:
{architecture_context}

FILE PATH:
{file_path}

FILE DESCRIPTION:
{spec["description"]}

PROJECT DEPENDENCIES:
{json.dumps(manifest.get("dependencies", []))}

RULES:

- Generate only this file's contents.
- Use React, TypeScript and Vite where applicable.
- Use src/main.tsx as the application entry point.
- Use src/App.tsx as the root component.
- Ensure index.html references /src/main.tsx.
- Use VITE_API_BASE_URL for backend communication.
- Follow the supplied API endpoints and methods.
- Do not invent backend endpoints.
- Keep imports consistent with the manifest.
- Generate complete, executable code.
- Do not return JSON or Markdown code fences.
- Do not explain the code.
"""

        content = _generate_frontend_file(
            file_path,
            file_prompt
        )

        generated_files.append(
            GeneratedFile(
                path=file_path,
                content=content,
                description=spec["description"]
            )
        )

    # STEP 4: Build the complete generation result.

    result_data = {
        "project_name": manifest.get(
            "project_name",
            "generated_fullstack_app"
        ),
        "project_structure": [
            file.path for file in generated_files
        ],
        "files": [
            file.model_dump()
            for file in generated_files
        ],
        "dependencies": manifest.get("dependencies", []),
        "generation_notes": manifest.get(
            "generation_notes", []
        )
    }

    try:
        result = CodeGenerationResult.model_validate(result_data)

    except ValidationError as error:
        raise ValueError(
            f"Frontend generation result validation failed: {error}"
        ) from error

    # STEP 5: Validate and repair the complete frontend.

    for attempt in range(MAX_FRONTEND_REPAIR_ATTEMPTS + 1):

        validation = validate_frontend(result)

        if validation["valid"]:
            print(
                "[FRONTEND VALIDATION] Passed. "
                f"Files checked: {validation['files_checked']}. "
                f"Repair attempts: {attempt}."
            )

            return result

        print(
            f"[FRONTEND VALIDATION] Failed on attempt {attempt + 1}."
        )

        for error in validation["errors"]:
            print(f"[FRONTEND VALIDATION ERROR] {error}")

        if attempt == MAX_FRONTEND_REPAIR_ATTEMPTS:
            break

        print(
            f"[FRONTEND REPAIR] Starting attempt {attempt + 1}..."
        )

        result = _repair_frontend_files(
            result,
            validation["errors"]
        )

        # Validate the file limit after repair.
        if len(result.files) > MAX_FRONTEND_FILES:
            raise ValueError(
                "Frontend repair exceeded the maximum file limit."
            )

    raise ValueError(
        "Frontend generation failed structural validation "
        f"after {MAX_FRONTEND_REPAIR_ATTEMPTS} repair attempts. "
        "The project was rejected."
    )

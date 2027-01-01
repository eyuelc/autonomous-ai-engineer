import re
from pathlib import Path, PureWindowsPath

from app.schemas.code import CodeGenerationResult


PROJECT_ROOT = Path(__file__).resolve().parents[3] / "generated_projects"


def write_project(project: CodeGenerationResult) -> str:

    # Create a safe project folder name
    project_name = re.sub(
        r"[^a-zA-Z0-9_-]+",
        "_",
        project.project_name
    ).strip("_-")

    if not project_name:
        raise ValueError("Invalid project name")

    project_dir = PROJECT_ROOT / project_name

    # Never overwrite an existing project
    if project_dir.exists():
        raise FileExistsError(
            f"Project already exists: {project_name}"
        )

    # Validate all file paths before writing anything
    validated_files = []
    seen_paths = set()

    for file in project.files:

        windows_path = PureWindowsPath(file.path)
        relative_path = Path(file.path)

        if (
            relative_path.is_absolute()
            or windows_path.is_absolute()
            or windows_path.drive
            or ".." in relative_path.parts
            or ".." in windows_path.parts
        ):
            raise ValueError(f"Unsafe file path: {file.path}")

        if file.path in seen_paths:
            raise ValueError(f"Duplicate file path: {file.path}")

        seen_paths.add(file.path)

        destination = (project_dir / relative_path).resolve()

        if not destination.is_relative_to(project_dir.resolve()):
            raise ValueError(f"Unsafe file destination: {file.path}")

        validated_files.append((destination, file.content))

    # Write the generated files
    for destination, content in validated_files:
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(content, encoding="utf-8")

    return str(project_dir)
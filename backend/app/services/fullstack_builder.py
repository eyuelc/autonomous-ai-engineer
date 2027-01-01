
from app.schemas.code import CodeGenerationResult, GeneratedFile


def combine_fullstack_project(
    backend: CodeGenerationResult,
    frontend: CodeGenerationResult
) -> CodeGenerationResult:

    backend_files = []
    frontend_files = []

    # Put backend files inside the backend directory.
    for file in backend.files:
        path = file.path.replace("\\", "/")

        if not path.startswith("backend/"):
            path = f"backend/{path}"

        backend_files.append(
            GeneratedFile(
                path=path,
                content=file.content,
                description=file.description
            )
        )

    # Put frontend files inside the frontend directory.
    for file in frontend.files:
        path = file.path.replace("\\", "/")

        if not path.startswith("frontend/"):
            path = f"frontend/{path}"

        frontend_files.append(
            GeneratedFile(
                path=path,
                content=file.content,
                description=file.description
            )
        )

    combined_files = backend_files + frontend_files

    # Detect duplicate paths before writing.
    paths = [file.path for file in combined_files]

    if len(paths) != len(set(paths)):
        raise ValueError(
            "Duplicate file paths detected while combining frontend and backend."
        )

    project_structure = [
        file.path for file in combined_files
    ]

    return CodeGenerationResult(
        project_name=backend.project_name,
        project_structure=project_structure,
        files=combined_files,
        dependencies=sorted(
            set(backend.dependencies + frontend.dependencies)
        ),
        generation_notes=(
            backend.generation_notes +
            frontend.generation_notes +
            ["Frontend and backend successfully combined."]
        )
    )

from app.agents.architecture_agent import design_architecture
from app.schemas.requirements import RequirementsDocument

from app.agents.frontend_agent import generate_frontend
from app.agents.integration_agent import analyze_integration
from app.services.fullstack_builder import combine_fullstack_project

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.orchestrator.workflow import workflow
from app.services.sandbox import execute_project, execute_frontend_build

from app.services.llm import generate_response
from app.agents.requirements_agent import analyze_requirements
from app.services.project_writer import write_project
from app.schemas.code import CodeGenerationResult
from app.agents.testing_agent import generate_tests
from app.agents.review_agent import review_project
from app.agents.repair_agent import repair_project

from app.agents.developer_agent import generate_project
from app.schemas.architecture import ArchitectureDocument

from pathlib import Path
from app.services.project_writer import PROJECT_ROOT

app = FastAPI(
    title="Autonomous AI Engineer",
    description="Multi-agent AI software engineering platform",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class PromptRequest(BaseModel):
    prompt: str

@app.get("/")
def root():
    return {
        "message": "Autonomous AI Engineer API is running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


@app.post("/api/v1/ai/test")
def test_ai(request: PromptRequest):
    try:
        result = generate_response(request.prompt)

        return {
            "success": True,
            "response": result
        }

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"AI provider request failed: {str(error)}"
        )

class RequirementsRequest(BaseModel):
    project_description: str

@app.post("/api/v1/agents/requirements")
def requirements_agent(request: RequirementsRequest):

    try:
        result = analyze_requirements(request.project_description)

        return {
            "success": True,
            "requirements": result.model_dump()
        }

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"Requirements analysis failed: {str(error)}"
        )

class ArchitectureRequest(BaseModel):
    requirements: RequirementsDocument

@app.post("/api/v1/agents/architecture")
def architecture_agent(request: ArchitectureRequest):

    try:
        requirements_data = request.requirements.model_dump()

        result = design_architecture(requirements_data)

        return {
            "success": True,
            "architecture": result.model_dump()
        }

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"Architecture design failed: {str(error)}"
        )

class WorkflowRequest(BaseModel):
    project_description: str

class FullStackGenerationRequest(BaseModel):
    project_description: str


@app.post("/api/v1/workflows/design")
def run_design_workflow(request: WorkflowRequest):

    try:
        result = workflow.invoke({
            "project_description": request.project_description,
            "requirements": {},
            "architecture": {}
        })

        return {
            "success": True,
            "requirements": result["requirements"],
            "architecture": result["architecture"]
        }

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"Workflow execution failed: {str(error)}"
        )

class DeveloperRequest(BaseModel):
    architecture: ArchitectureDocument


@app.post("/api/v1/agents/developer")
def developer_agent(request: DeveloperRequest):

    try:
        architecture_data = request.architecture.model_dump()

        result = generate_project(architecture_data)

        return {
            "success": True,
            "generated_project": result.model_dump()
        }

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"Code generation failed: {str(error)}"
        )

@app.post("/api/v1/projects/save")
def save_generated_project(request: CodeGenerationResult):

    try:
        project_path = write_project(request)

        return {
            "success": True,
            "message": "Project saved successfully",
            "project_name": request.project_name,
            "project_path": project_path,
            "files_created": len(request.files)
        }

    except FileExistsError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Project saving failed: {str(error)}"
        )



class TestingRequest(BaseModel):
    project_name: str
    project_files: list[dict]


@app.post("/api/v1/agents/testing")
def testing_agent(request: TestingRequest):

    try:
        result = generate_tests(
            project_name=request.project_name,
            project_files=request.project_files
        )

        return {
            "success": True,
            "testing_result": result.model_dump()
        }

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"Test generation failed: {str(error)}"
        )

class ReviewRequest(BaseModel):
    project_name: str
    project_files: list[dict]
    requirements: dict | None = None
    architecture: dict | None = None
    test_results: dict | None = None


@app.post("/api/v1/agents/review")
def code_review_agent(request: ReviewRequest):

    try:
        result = review_project(
            project_name=request.project_name,
            project_files=request.project_files,
            requirements=request.requirements,
            architecture=request.architecture,
            test_results=request.test_results
        )

        return {
            "success": True,
            "review_result": result.model_dump()
        }

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"Code review failed: {str(error)}"
        )


class RepairRequest(BaseModel):
    project_name: str
    project_files: list[dict]
    review_results: dict | None = None
    test_results: dict | None = None
    requirements: dict | None = None
    architecture: dict | None = None


@app.post("/api/v1/agents/repair")
def code_repair_agent(request: RepairRequest):

    try:
        result = repair_project(
            project_name=request.project_name,
            project_files=request.project_files,
            review_results=request.review_results,
            test_results=request.test_results,
            requirements=request.requirements,
            architecture=request.architecture
        )

        return {
            "success": True,
            "repair_result": result.model_dump()
        }

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"Code repair failed: {str(error)}"
        )

class ProjectExecutionRequest(BaseModel):
    project_path: str

@app.post("/api/v1/projects/execute")
def execute_generated_project(request: ProjectExecutionRequest):
    try:
        result = execute_project(request.project_path)

        return {
            "success": True,
            "execution_result": result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Project execution failed: {str(error)}"
        )

class AutomatedReviewRequest(BaseModel):
    project_name: str
    requirements: dict | None = None
    architecture: dict | None = None

@app.post("/api/v1/workflows/test-and-review")
def automated_test_and_review(request: AutomatedReviewRequest):

    try:
        project_dir = (PROJECT_ROOT / request.project_name).resolve()

        if not project_dir.is_relative_to(PROJECT_ROOT.resolve()):
            raise HTTPException(
                status_code=400,
                detail="Invalid project name"
            )

        if not project_dir.exists() or not project_dir.is_dir():
            raise HTTPException(
                status_code=404,
                detail="Project not found"
            )

        # Collect project source files.
        project_files = []

        ignored = {
            ".venv",
            "__pycache__",
            ".git",
            ".pytest_cache"
        }

        for file_path in project_dir.rglob("*"):

            if not file_path.is_file():
                continue

            if any(part in ignored for part in file_path.parts):
                continue

            if file_path.suffix not in {".py", ".txt", ".toml", ".json", ".md"}:
                continue

            project_files.append({
                "path": file_path.relative_to(project_dir).as_posix(),
                "content": file_path.read_text(encoding="utf-8")
            })

        # Execute tests inside Docker.
        execution_result = execute_project(str(project_dir))

        # Review the project using actual execution results.
        review_result = review_project(
            project_name=request.project_name,
            project_files=project_files,
            requirements=request.requirements,
            architecture=request.architecture,
            test_results=execution_result
        )

        return {
            "success": True,
            "execution_result": execution_result,
            "review_result": review_result.model_dump()
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Automated review failed: {str(error)}"
        )

class AutomatedRepairRequest(BaseModel):
    project_name: str
    requirements: dict | None = None
    architecture: dict | None = None


@app.post("/api/v1/workflows/test-review-repair")
def automated_test_review_repair(request: AutomatedRepairRequest):

    try:
        project_dir = (PROJECT_ROOT / request.project_name).resolve()

        if not project_dir.is_relative_to(PROJECT_ROOT.resolve()):
            raise HTTPException(
                status_code=400,
                detail="Invalid project name"
            )

        if not project_dir.exists() or not project_dir.is_dir():
            raise HTTPException(
                status_code=404,
                detail="Project not found"
            )

        project_files = []

        ignored = {
            ".venv",
            "__pycache__",
            ".git",
            ".pytest_cache"
        }

        for file_path in project_dir.rglob("*"):

            if not file_path.is_file():
                continue

            if any(part in ignored for part in file_path.parts):
                continue

            if file_path.suffix not in {
                ".py", ".txt", ".toml", ".json", ".md"
            }:
                continue

            project_files.append({
                "path": file_path.relative_to(project_dir).as_posix(),
                "content": file_path.read_text(encoding="utf-8")
            })

        # 1. Execute tests
        execution_result = execute_project(str(project_dir))

        # 2. Review project
        review_result = review_project(
            project_name=request.project_name,
            project_files=project_files,
            requirements=request.requirements,
            architecture=request.architecture,
            test_results=execution_result
        )

        # 3. Ask Repair Agent to fix identified issues
        repair_result = repair_project(
            project_name=request.project_name,
            project_files=project_files,
            review_results=review_result.model_dump(),
            test_results=execution_result,
            requirements=request.requirements,
            architecture=request.architecture
        )

        return {
            "success": True,
            "execution_result": execution_result,
            "review_result": review_result.model_dump(),
            "repair_result": repair_result.model_dump()
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Automated repair workflow failed: {str(error)}"
        )


@app.post("/api/v1/workflows/fullstack-generate")
def generate_fullstack_application(request: FullStackGenerationRequest):

    try:
        # 1. Analyze requirements
        requirements = analyze_requirements(
            request.project_description
        )

        requirements_data = requirements.model_dump()

        # 2. Design full-stack architecture
        architecture = design_architecture(
            requirements_data
        )

        architecture_data = architecture.model_dump()

        # 3. Generate backend
        backend_result = generate_project(
            architecture_data
        )

        # 4. Generate frontend
        frontend_result = generate_frontend(
            architecture_data
        )

        # 5. Analyze frontend/backend compatibility
        integration_result = analyze_integration(
            architecture=architecture_data,
            backend_files=[
                file.model_dump()
                for file in backend_result.files
            ],
            frontend_files=[
                file.model_dump()
                for file in frontend_result.files
            ],
            project_name=backend_result.project_name
        )

        # 6. Combine frontend and backend files
        combined_project = combine_fullstack_project(
            backend=backend_result,
            frontend=frontend_result
        )

        # 7. Save complete application
        project_path = write_project(combined_project)

        # 8. Verify frontend installation and production build
        frontend_build_result = execute_frontend_build(
            project_path
        )

        if not frontend_build_result["success"]:
            return {
                "success": False,
                "message": "Frontend build verification failed.",
                "project_path": project_path,
                "frontend_build_result": frontend_build_result
            }

        return {
            "success": True,
            "message": "Full-stack application generated successfully",

            "requirements": requirements_data,

            "architecture": architecture_data,

            "backend_generation": {
                "files_generated": len(backend_result.files),
                "generation_notes": backend_result.generation_notes
            },

            "frontend_generation": {
                "files_generated": len(frontend_result.files),
                "generation_notes": frontend_result.generation_notes
            },

            "integration_result": integration_result.model_dump(),
            "frontend_build_result": frontend_build_result,
            "generated_project": {
                "project_name": combined_project.project_name,
                "project_path": project_path,
                "files_created": len(combined_project.files),
                "project_structure": combined_project.project_structure
            }
        }

    except FileExistsError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Full-stack generation failed: {str(error)}"
        )

from pydantic import BaseModel, Field


class GeneratedFile(BaseModel):
    path: str
    content: str
    description: str = ""


class CodeGenerationResult(BaseModel):
    project_name: str
    project_structure: list[str] = Field(default_factory=list)
    files: list[GeneratedFile]
    dependencies: list[str] = Field(default_factory=list)
    generation_notes: list[str] = Field(default_factory=list)

from pydantic import BaseModel, Field
from typing import Literal


class TestCase(BaseModel):
    name: str
    description: str
    test_type: Literal[
        "unit",
        "integration",
        "functional",
        "edge_case"
    ]
    target_file: str
    test_code: str


class TestGenerationResult(BaseModel):
    project_name: str
    test_cases: list[TestCase] = Field(default_factory=list)
    test_files: list[str] = Field(default_factory=list)
    generation_notes: list[str] = Field(default_factory=list)

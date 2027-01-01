
from pydantic import BaseModel, Field
from typing import Literal


class IntegrationIssue(BaseModel):
    title: str
    description: str
    severity: Literal["critical", "high", "medium", "low"]
    file_path: str = ""
    recommendation: str


class IntegrationResult(BaseModel):
    project_name: str
    integration_status: Literal[
        "compatible",
        "partially_compatible",
        "incompatible"
    ]
    summary: str

    matched_endpoints: list[str] = Field(default_factory=list)
    unmatched_endpoints: list[str] = Field(default_factory=list)

    issues: list[IntegrationIssue] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)

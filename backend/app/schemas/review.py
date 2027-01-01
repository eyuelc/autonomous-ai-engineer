
from pydantic import BaseModel, Field
from typing import Literal


class ReviewFinding(BaseModel):
    title: str
    description: str

    severity: Literal[
        "critical",
        "high",
        "medium",
        "low"
    ]

    category: Literal[
        "bug",
        "security",
        "performance",
        "code_quality",
        "maintainability",
        "error_handling",
        "testing",
        "validation",
        "missing_tests",
        "test"
    ]

    file_path: str
    line_reference: str = ""

    impact: str
    recommendation: str


class CodeReviewResult(BaseModel):
    project_name: str

    overall_status: Literal[
        "approved",
        "approved_with_warnings",
        "needs_improvement",
        "rejected"
    ]

    overall_score: int = Field(ge=0, le=100)

    summary: str

    findings: list[ReviewFinding] = Field(
        default_factory=list
    )

    strengths: list[str] = Field(
        default_factory=list
    )

    missing_tests: list[str] = Field(
        default_factory=list
    )

    recommendations: list[str] = Field(
        default_factory=list
    )

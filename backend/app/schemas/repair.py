
from pydantic import BaseModel, Field
from typing import Literal


class RepairedFile(BaseModel):
    path: str
    content: str
    description: str = ""


class RepairChange(BaseModel):
    file_path: str
    issue_addressed: str
    change_description: str
    reason: str


class CodeRepairResult(BaseModel):
    project_name: str

    repair_status: Literal[
        "repaired",
        "partially_repaired",
        "unable_to_repair",
        "no_changes_needed"
    ]

    summary: str

    repaired_files: list[RepairedFile] = Field(
        default_factory=list
    )

    changes: list[RepairChange] = Field(
        default_factory=list
    )

    unresolved_issues: list[str] = Field(
        default_factory=list
    )

    repair_notes: list[str] = Field(
        default_factory=list
    )

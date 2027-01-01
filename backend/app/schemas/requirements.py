
from pydantic import BaseModel
from typing import Literal


class FunctionalRequirement(BaseModel):
    id: str
    description: str
    priority: Literal["high", "medium", "low"]
    acceptance_criteria: list[str]


class NonFunctionalRequirement(BaseModel):
    category: str
    description: str
    priority: Literal["high", "medium", "low"]


class UserRole(BaseModel):
    name: str
    description: str


class RequirementsDocument(BaseModel):
    project_name: str
    project_summary: str

    functional_requirements: list[FunctionalRequirement]
    non_functional_requirements: list[NonFunctionalRequirement]

    user_roles: list[UserRole]
    assumptions: list[str]
    open_questions: list[str]

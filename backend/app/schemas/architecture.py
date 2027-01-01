
from pydantic import BaseModel
from typing import Literal


class Technology(BaseModel):
    name: str
    purpose: str
    justification: str


class DatabaseField(BaseModel):
    name: str
    data_type: str
    constraints: list[str]


class DatabaseEntity(BaseModel):
    name: str
    description: str
    fields: list[DatabaseField]
    relationships: list[str]


class APIEndpoint(BaseModel):
    method: Literal["GET", "POST", "PUT", "PATCH", "DELETE"]
    path: str
    description: str
    authentication_required: bool


class ApplicationModule(BaseModel):
    name: str
    description: str
    responsibilities: list[str]


class FrontendArchitecture(BaseModel):
    framework: str
    language: str
    styling: str
    pages: list[str]
    components: list[str]
    state_management: str
    api_integration: str


class BackendArchitecture(BaseModel):
    framework: str
    language: str
    database: str
    orm: str
    authentication: str
    api_style: str


class ArchitectureDocument(BaseModel):
    architecture_style: str
    system_overview: str

    technologies: list[Technology]
    application_modules: list[ApplicationModule]
    database_entities: list[DatabaseEntity]
    api_endpoints: list[APIEndpoint]

    frontend_architecture: FrontendArchitecture
    backend_architecture: BackendArchitecture

    security_considerations: list[str]
    scalability_considerations: list[str]
    technical_risks: list[str]

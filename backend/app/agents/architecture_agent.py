
import json

from pydantic import ValidationError

from app.services.llm import generate_response
from app.schemas.architecture import ArchitectureDocument


SYSTEM_INSTRUCTIONS = """
You are a senior full-stack software architect.

Design practical, maintainable applications using:

Frontend: React, TypeScript, Vite, Tailwind CSS, Axios, React Router.
Backend: Python, FastAPI, SQLAlchemy, SQLite, Pydantic.

Return ONLY valid JSON. Do not use Markdown or explanations.

REQUIRED TOP-LEVEL PROPERTIES:
architecture_style, system_overview, technologies,
application_modules, database_entities, api_endpoints,
frontend_architecture, backend_architecture,
security_considerations, scalability_considerations,
technical_risks.

EXACT NESTED OBJECT STRUCTURES:

Every technology MUST contain:
{
  "name": "string",
  "purpose": "string",
  "justification": "string"
}

Every application module MUST contain:
{
  "name": "string",
  "description": "string",
  "responsibilities": ["string"]
}

Every database entity MUST contain:
{
  "name": "string",
  "description": "string",
  "fields": [
    {
      "name": "string",
      "data_type": "string",
      "constraints": ["string"]
    }
  ],
  "relationships": ["string"]
}

Every API endpoint MUST contain:
{
  "method": "GET",
  "path": "string",
  "description": "string",
  "authentication_required": false
}

FRONTEND ARCHITECTURE MUST contain exactly these properties:
{
  "framework": "string",
  "language": "string",
  "styling": "string",
  "pages": ["string"],
  "components": ["string"],
  "state_management": "string",
  "api_integration": "string"
}

IMPORTANT:
- state_management MUST be a string, never an array or object.
- api_integration MUST be a string, never an array or object.
- framework, language, and styling MUST be strings.
- pages and components MUST be arrays of strings.

BACKEND ARCHITECTURE MUST contain:
framework, language, database, orm, authentication, api_style.

Use only GET, POST, PUT, PATCH, DELETE as HTTP methods.

All properties are required.
Use empty arrays when collections have no entries.
Never return an object where a string is expected.
"""


def _normalize_architecture(data: dict) -> dict:
    """Normalize common incomplete or incorrectly typed AI output."""

    if not isinstance(data, dict):
        raise ValueError("Architecture response must be a JSON object.")

    # Normalize technologies.
    for technology in data.get("technologies", []):
        if isinstance(technology, dict):
            name = technology.get("name", "Technology")

            technology.setdefault(
                "purpose",
                f"Used as part of the application's technology stack."
            )
            technology.setdefault(
                "justification",
                f"{name} was selected to support the application's implementation."
            )

    # Normalize application modules.
    for module in data.get("application_modules", []):
        if isinstance(module, dict):
            name = module.get("name", "Application")

            module.setdefault(
                "description",
                f"The {name} module handles its related application functionality."
            )
            module.setdefault("responsibilities", [])

    # Normalize database entities and relationships.
    for entity in data.get("database_entities", []):
        if isinstance(entity, dict):
            relationships = entity.get("relationships", [])

            if isinstance(relationships, list):
                normalized_relationships = []

                for relationship in relationships:
                    if isinstance(relationship, dict):
                        description = (
                            f"{relationship.get('type', 'related')} relationship "
                            f"with {relationship.get('entity', 'another entity')} "
                            f"using {relationship.get('field', 'a related field')}"
                        )
                        normalized_relationships.append(description)

                    elif isinstance(relationship, str):
                        normalized_relationships.append(relationship)

                    else:
                        normalized_relationships.append(str(relationship))

                entity["relationships"] = normalized_relationships

    return data


def _validate_architecture(data: dict) -> ArchitectureDocument:

    data = _normalize_architecture(data)

    required_sections = [
        "architecture_style",
        "system_overview",
        "technologies",
        "application_modules",
        "database_entities",
        "api_endpoints",
        "frontend_architecture",
        "backend_architecture",
        "security_considerations",
        "scalability_considerations",
        "technical_risks"
    ]

    missing = [
        section
        for section in required_sections
        if section not in data
    ]

    if missing:
        raise ValueError(
            "Missing architecture sections: "
            + ", ".join(missing)
        )

    return ArchitectureDocument.model_validate(data)


def design_architecture(requirements: dict) -> ArchitectureDocument:

    requirements_context = json.dumps(
        requirements,
        separators=(",", ":")
    )

    prompt = f"""
Design a full-stack architecture for this application.

REQUIREMENTS:
{requirements_context}

SCOPE LIMITS:
- Maximum 6 technologies.
- Maximum 5 application modules.
- Maximum 4 database entities.
- Maximum 6 fields per database entity.
- Maximum 8 API endpoints.
- Maximum 4 frontend pages.
- Maximum 8 frontend components.

OUTPUT SIMPLICITY:
- Keep all descriptions under 15 words.
- Keep responsibilities to a maximum of 3 per module.
- Keep constraints to a maximum of 3 strings per field.
- Use empty arrays when there are no relationships.
- Never include empty strings in arrays.
- Never include explanations outside the JSON object.
- Do not add unnecessary architectural details.

DESIGN RULES:
- Implement only requested or essential features.
- Avoid unnecessary entities and functionality.
- Every frontend API operation must have a matching backend endpoint.
- Keep descriptions concise.
- Every technology must include name, purpose, justification.
- Every module must include name, description, responsibilities.
- Every entity must include name, description, fields, relationships.
- Every relationship must be a string.
- Every field must include name, data_type, constraints.

Return one complete JSON object with all required properties.
"""

    response = generate_response(
        SYSTEM_INSTRUCTIONS + "\n\n" + prompt,
        json_mode=True
    )

    try:
        data = json.loads(response)
        return _validate_architecture(data)

    except (json.JSONDecodeError, ValidationError, ValueError) as error:

        first_error = str(error)

        print(
            "[ARCHITECTURE AGENT] "
            f"First response failed validation: {first_error}"
        )

    repair_prompt = f"""
Your previous architecture response was invalid.

VALIDATION ERROR:
{first_error}

PREVIOUS RESPONSE:
{response}

REQUIREMENTS:
{requirements_context}

Generate a corrected complete architecture JSON object.

IMPORTANT:
- Every technology needs name, purpose, justification.
- Every module needs name, description, responsibilities.
- Every database entity needs name, description, fields, relationships.
- Every relationship must be a string, not an object.
- Every database field needs name, data_type, constraints.
- Include all required top-level properties.
- Follow the exact JSON structures in the system instructions.

Return ONLY valid JSON.
"""

    corrected_response = generate_response(
        SYSTEM_INSTRUCTIONS + "\n\n" + repair_prompt,
        json_mode=True
    )

    try:
        corrected_data = json.loads(corrected_response)
        return _validate_architecture(corrected_data)

    except (json.JSONDecodeError, ValidationError, ValueError) as error:

        raise ValueError(
            "Architecture generation failed after one correction attempt. "
            f"Validation error: {error}. "
            f"Response: {corrected_response[:1500]}"
        ) from error


import json

from pydantic import ValidationError

from app.services.llm import generate_response
from app.schemas.requirements import RequirementsDocument


SYSTEM_INSTRUCTIONS = """
You are a senior software requirements analyst.

Analyze software descriptions and produce structured requirements.

Identify:
1. Functional requirements.
2. Non-functional requirements.
3. User roles.
4. Assumptions.
5. Open questions.

RULES:

- Give every functional requirement a unique ID.
- Assign priority: high, medium, or low.
- Include measurable acceptance criteria.
- Do not invent details.
- Every required field must be included.
- acceptance_criteria must ALWAYS be a JSON array of strings.
- Non-functional requirements must include category.
- User roles must use name and description.
- Return only valid JSON.
- Do not use Markdown code fences.

Required structure:

{
    "project_name": "string",
    "project_summary": "string",
    "functional_requirements": [
        {
            "id": "FR-001",
            "description": "string",
            "priority": "high",
            "acceptance_criteria": ["string"]
        }
    ],
    "non_functional_requirements": [
        {
            "category": "performance",
            "description": "string",
            "priority": "medium"
        }
    ],
    "user_roles": [
        {
            "name": "Administrator",
            "description": "string"
        }
    ],
    "assumptions": [],
    "open_questions": []
}
"""


def normalize_requirements(data: dict) -> dict:

    # Ensure collection fields exist.
    collection_fields = [
        "functional_requirements",
        "non_functional_requirements",
        "user_roles",
        "assumptions",
        "open_questions"
    ]

    for field in collection_fields:
        if not isinstance(data.get(field), list):
            data[field] = []

    # Normalize functional requirements.
    for index, requirement in enumerate(data["functional_requirements"]):

        if not isinstance(requirement, dict):
            raise ValueError(
                f"Invalid functional requirement at index {index}"
            )

        criteria = requirement.get("acceptance_criteria", [])

        if isinstance(criteria, str):
            requirement["acceptance_criteria"] = [criteria]

        elif not isinstance(criteria, list):
            requirement["acceptance_criteria"] = []

        requirement["acceptance_criteria"] = [
            str(item) for item in requirement["acceptance_criteria"]
        ]

        requirement.setdefault("id", f"FR-{index + 1:03d}")

    # Normalize non-functional requirements.
    for index, requirement in enumerate(data["non_functional_requirements"]):

        if not isinstance(requirement, dict):
            raise ValueError(
                f"Invalid non-functional requirement at index {index}"
            )

        if "category" not in requirement:
            requirement["category"] = requirement.pop(
                "type",
                "general"
            )

        if "description" not in requirement:
            requirement["description"] = requirement.get(
                "requirement",
                ""
            )

    # Normalize user roles.
    for index, role in enumerate(data["user_roles"]):

        if not isinstance(role, dict):
            raise ValueError(
                f"Invalid user role at index {index}"
            )

        if "name" not in role:
            role["name"] = role.get(
                "role",
                f"User {index + 1}"
            )

        if "description" not in role:
            permissions = role.get("permissions", [])

            if isinstance(permissions, list):
                role["description"] = (
                    "Permissions: " + ", ".join(map(str, permissions))
                    if permissions else "Application user."
                )
            else:
                role["description"] = str(permissions)
        # Normalize assumptions and open questions.
    for field in ["assumptions", "open_questions"]:

        normalized_items = []

        for item in data[field]:

            if isinstance(item, dict):
                value = (
                    item.get("item")
                    or item.get("description")
                    or item.get("question")
                    or item.get("text")
                )

                if value is not None:
                    normalized_items.append(str(value))

            elif isinstance(item, str):
                normalized_items.append(item)

            else:
                normalized_items.append(str(item))

        data[field] = normalized_items
    return data


def analyze_requirements(project_description: str) -> RequirementsDocument:

    prompt = f"""
Analyze this software project description:

{project_description}

IMPORTANT:
- Return every required field.
- acceptance_criteria must be an array of strings.
- Non-functional requirements must have category, description and priority.
- User roles must have name and description.
- Use empty arrays when necessary.

Return only valid JSON.
"""

    response = generate_response(
        SYSTEM_INSTRUCTIONS + "\n\n" + prompt,
        json_mode=True
    )

    try:
        data = json.loads(response)

        if not isinstance(data, dict):
            raise ValueError("The AI response must be a JSON object.")

        data = normalize_requirements(data)

        return RequirementsDocument.model_validate(data)

    except (json.JSONDecodeError, ValidationError, ValueError) as error:
        raise ValueError(
            f"The AI returned an invalid requirements document: {error}"
        ) from error

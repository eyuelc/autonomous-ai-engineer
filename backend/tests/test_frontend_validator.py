import json

from app.agents.frontend_agent import (
    _repair_frontend_files,
    generate_frontend,
)
from app.schemas.code import CodeGenerationResult, GeneratedFile

from types import SimpleNamespace

from app.services.frontend_validator import validate_frontend


def make_project(files):
    return SimpleNamespace(
        files=[
            SimpleNamespace(path=path, content=content)
            for path, content in files.items()
        ]
    )


def test_valid_default_import():
    project = make_project({
        "frontend/package.json": '{"dependencies": {"react": "^18.0.0"}}',
        "frontend/index.html": '<script type="module" src="/src/main.tsx"></script>',
        "frontend/vite.config.ts": "",
        "frontend/tsconfig.json": "{}",
        "frontend/src/App.tsx": "export default App;",
        "frontend/src/components/NavBar.tsx": """
            const NavBar = () => null;
            export default NavBar;
        """,
        "frontend/src/main.tsx": """
            import NavBar from './components/NavBar';
            export default NavBar;
        """,
    })

    result = validate_frontend(project)
    assert result["valid"] is True


def test_detect_default_named_export_mismatch():
    project = make_project({
        "frontend/package.json": '{"dependencies": {"react": "^18.0.0"}}',
        "frontend/index.html": '<script type="module" src="/src/main.tsx"></script>',
        "frontend/vite.config.ts": "",
        "frontend/tsconfig.json": "{}",
        "frontend/src/App.tsx": "export default App;",
        "frontend/src/components/NavBar.tsx": """
            const NavBar = () => null;
            export default NavBar;
        """,
        "frontend/src/main.tsx": """
            import { NavBar } from './components/NavBar';
        """,
    })

    result = validate_frontend(project)
    assert result["valid"] is False
    assert any(
        "named export 'NavBar'" in error
        for error in result["errors"]
    )


def test_detect_missing_imported_file():
    project = make_project({
        "frontend/package.json": '{"dependencies": {"react": "^18.0.0"}}',
        "frontend/index.html": '<script type="module" src="/src/main.tsx"></script>',
        "frontend/vite.config.ts": "",
        "frontend/tsconfig.json": "{}",
        "frontend/src/App.tsx": "export default App;",
        "frontend/src/main.tsx": """
            import NavBar from './components/NavBar';
        """,
    })

    result = validate_frontend(project)
    assert result["valid"] is False
    assert any(
        "does not exist" in error
        for error in result["errors"]
    )

def test_detect_undeclared_dependency():
    project = make_project({
        "frontend/package.json": '{"dependencies": {"react": "^18.0.0"}}',
        "frontend/index.html": '<script type="module" src="/src/main.tsx"></script>',
        "frontend/vite.config.ts": "",
        "frontend/tsconfig.json": "{}",
        "frontend/src/App.tsx": """
            import React from 'react';
            import axios from 'axios';

            export default function App() {
                return null;
            }
        """,
        "frontend/src/main.tsx": """
            import App from './App';
        """,
    })

    result = validate_frontend(project)

    assert result["valid"] is False
    assert any(
        "axios" in error
        for error in result["errors"]
    )

def test_frontend_repair_replaces_broken_file(monkeypatch):
    project = CodeGenerationResult(
        project_name="test-app",
        project_structure=[
            "frontend/src/App.tsx",
            "frontend/src/components/NavBar.tsx",
        ],
        files=[
            GeneratedFile(
                path="frontend/src/App.tsx",
                content="import { NavBar } from './components/NavBar';",
                description="Application component",
            ),
            GeneratedFile(
                path="frontend/src/components/NavBar.tsx",
                content="const NavBar = () => null; export default NavBar;",
                description="Navigation component",
            ),
        ],
    )

    mocked_response = json.dumps({
        "files": [
            {
                "path": "frontend/src/App.tsx",
                "content": (
                    "import NavBar from './components/NavBar';\n"
                    "export default NavBar;"
                ),
            }
        ]
    })

    monkeypatch.setattr(
        "app.agents.frontend_agent.generate_response",
        lambda *args, **kwargs: mocked_response,
    )

    repaired = _repair_frontend_files(
        project,
        ["Incorrect named export in App.tsx"],
    )

    app_file = next(
        file for file in repaired.files
        if file.path == "frontend/src/App.tsx"
    )

    assert "import NavBar from" in app_file.content
    assert "export default NavBar" in app_file.content

def test_repaired_frontend_passes_validation(monkeypatch):
    project = make_project({
        "frontend/package.json": '{"dependencies": {"react": "^18.0.0"}}',
        "frontend/index.html": '<script type="module" src="/src/main.tsx"></script>',
        "frontend/vite.config.ts": "",
        "frontend/tsconfig.json": "{}",
        "frontend/src/App.tsx": """
            import { NavBar } from './components/NavBar';
        """,
        "frontend/src/components/NavBar.tsx": """
            const NavBar = () => null;
            export default NavBar;
        """,
        "frontend/src/main.tsx": """
            import App from './App';
        """,
    })

    project = CodeGenerationResult(
        project_name="test-app",
        project_structure=[file.path for file in project.files],
        files=[
            GeneratedFile(path=file.path, content=file.content)
            for file in project.files
        ],
    )

    mocked_response = json.dumps({
        "files": [{
            "path": "frontend/src/App.tsx",
            "content": """
                import NavBar from './components/NavBar';
                export default NavBar;
            """
        }]
    })

    monkeypatch.setattr(
        "app.agents.frontend_agent.generate_response",
        lambda *args, **kwargs: mocked_response,
    )

    errors = validate_frontend(project)["errors"]
    repaired = _repair_frontend_files(project, errors)

    result = validate_frontend(repaired)

    assert result["valid"] is True


def test_generate_frontend_creates_all_files_before_validation(monkeypatch):
    manifest = {
        "project_name": "test-app",
        "files": [
            {
                "path": "frontend/package.json",
                "description": "Package configuration"
            },
            {
                "path": "frontend/index.html",
                "description": "HTML entry point"
            },
            {
                "path": "frontend/vite.config.ts",
                "description": "Vite configuration"
            },
            {
                "path": "frontend/tsconfig.json",
                "description": "TypeScript configuration"
            },
            {
                "path": "frontend/src/App.tsx",
                "description": "Main application"
            },
            {
                "path": "frontend/src/main.tsx",
                "description": "Application entry point"
            }
        ],
        "dependencies": ["react"],
        "generation_notes": []
    }

    generation_calls = []

    def fake_generate_response(
            prompt,
            json_mode=False,
            max_tokens=None
        ):
        generation_calls.append(prompt)

        if "Design a compact React frontend project" in prompt:
            return json.dumps(manifest)

        return "export default function App() { return null; }"

    validation_calls = []

    def fake_validate_frontend(project):
        validation_calls.append(len(project.files))

        assert len(project.files) == 6

        return {
            "valid": True,
            "files_checked": len(project.files),
            "errors": []
        }

    monkeypatch.setattr(
        "app.agents.frontend_agent.generate_response",
        fake_generate_response
    )

    monkeypatch.setattr(
        "app.agents.frontend_agent.validate_frontend",
        fake_validate_frontend
    )

    result = generate_frontend({
        "project_name": "test-app"
    })

    assert len(result.files) == 6
    assert len(generation_calls) == 7
    assert validation_calls == [6]

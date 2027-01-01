
import json
import re
from pathlib import PurePosixPath


SOURCE_EXTENSIONS = [
    ".tsx",
    ".ts",
    ".jsx",
    ".js",
    ".css",
    ".json",
]

BUILTIN_MODULES = {
    "assert", "buffer", "child_process", "crypto",
    "events", "fs", "http", "https", "os",
    "path", "process", "stream", "url", "util",
}


def _resolve_local_import(importer_path, import_path, files):
    """Resolve a relative or @/ aliased import to a generated file."""

    if import_path.startswith("@/"):
        base = PurePosixPath("frontend/src") / import_path[2:]
    elif import_path.startswith("."):
        base = (
            PurePosixPath(importer_path).parent / import_path
        )
    else:
        return None

    base = PurePosixPath(str(base))

    candidates = [str(base)]

    if not base.suffix:
        candidates.extend(
            str(base) + ext for ext in SOURCE_EXTENSIONS
        )
        candidates.extend(
            str(base / ("index" + ext))
            for ext in SOURCE_EXTENSIONS
        )

    for candidate in candidates:
        normalized = str(PurePosixPath(candidate))

        if normalized in files:
            return normalized

    return None


def _extract_exports(content):
    """Extract common TypeScript and JavaScript export declarations."""

    named = set()
    has_default = False

    patterns = [
        r"\bexport\s+(?:async\s+)?(?:const|let|var|function|class|interface|type|enum)\s+([A-Za-z_$][\w$]*)",
        r"\bexport\s*\{\s*([^}]+)\s*\}",
    ]

    for match in re.finditer(patterns[0], content):
        named.add(match.group(1))

    for match in re.finditer(patterns[1], content):
        for item in match.group(1).split(","):
            parts = re.split(r"\s+as\s+", item.strip())
            if parts and parts[-1]:
                named.add(parts[-1].strip())

    if re.search(r"\bexport\s+default\b", content):
        has_default = True

    return named, has_default


def _extract_imports(content):
    """Extract imports and re-exports from source code."""

    pattern = (
        r"(?:import\s+(.+?)\s+from\s+|"
        r"export\s+\{([^}]+)\}\s+from\s+)"
        r"['\"]([^'\"]+)['\"]"
        r"|import\s+['\"]([^'\"]+)['\"]"
    )

    for match in re.finditer(pattern, content, re.DOTALL):
        clause = match.group(1) or match.group(2) or ""
        module = match.group(3) or match.group(4)

        yield clause.strip(), module


def _check_import_symbols(importer, clause, target, files):
    """Check default and named imports against local exports."""

    content = files[target]
    named_exports, has_default = _extract_exports(content)

    clause = re.sub(r"^\s*type\s+", "", clause).strip()

    if not clause:
        return []

    errors = []

    # Handle default imports, optionally followed by named imports.
    if not clause.startswith("{") and not clause.startswith("*"):
        default_name = clause.split(",")[0].strip()

        if default_name and not has_default:
            errors.append(
                f"{importer}: imports default export '{default_name}' "
                f"from {target}, but no default export exists."
            )

    named_match = re.search(r"\{([^}]+)\}", clause)

    if named_match:
        for item in named_match.group(1).split(","):
            item = item.strip()

            if not item:
                continue

            original_name = re.split(
                r"\s+as\s+", item
            )[0].strip()

            if original_name not in named_exports:
                errors.append(
                    f"{importer}: imports named export "
                    f"'{original_name}' from {target}, "
                    "but that export was not found."
                )

    return errors


def validate_frontend(project):
    """
    Validate generated frontend imports, exports,
    dependencies, and essential project files.
    """

    files = {
        str(PurePosixPath(file.path)): file.content
        for file in project.files
    }

    errors = []
    warnings = []

    required_files = [
        "frontend/package.json",
        "frontend/index.html",
        "frontend/vite.config.ts",
        "frontend/tsconfig.json",
        "frontend/src/App.tsx",
    ]

    for required in required_files:
        if required not in files:
            errors.append(
                f"Required frontend file is missing: {required}"
            )

    # Check package.json.
    package_data = {}

    if "frontend/package.json" in files:
        try:
            package_data = json.loads(
                files["frontend/package.json"]
            )
        except json.JSONDecodeError as error:
            errors.append(
                f"Invalid frontend/package.json: {error}"
            )

    declared_dependencies = set(
        package_data.get("dependencies", {}).keys()
    )

    declared_dependencies.update(
        package_data.get("devDependencies", {}).keys()
    )

    # Check source imports.
    import_pattern = re.compile(
        r"^(?:frontend/src/).+\.(?:tsx?|jsx?)$"
    )

    for importer, content in files.items():

        if not import_pattern.match(importer):
            continue

        for clause, module in _extract_imports(content):

            if module.startswith(".") or module.startswith("@/"):

                target = _resolve_local_import(
                    importer, module, files
                )

                if target is None:
                    errors.append(
                        f"{importer}: imported file '{module}' "
                        "does not exist."
                    )
                    continue

                errors.extend(
                    _check_import_symbols(
                        importer, clause, target, files
                    )
                )

            else:
                package = module.split("/")[0]

                if module.startswith("@"):
                    package_parts = module.split("/")
                    package = "/".join(package_parts[:2])

                if (
                    package not in BUILTIN_MODULES
                    and package not in declared_dependencies
                ):
                    errors.append(
                        f"{importer}: package '{package}' "
                        "is imported but not declared in package.json."
                    )

    # Check HTML entry-point references.
    index_html = files.get("frontend/index.html", "")

    entry_matches = re.findall(
        r'<script[^>]+src=["\']([^"\']+)["\']',
        index_html
    )

    for entry in entry_matches:
        if entry.startswith("/"):
            target = "frontend" + entry
        else:
            target = "frontend/" + entry

        if target not in files:
            errors.append(
                f"index.html references missing entry file: {target}"
            )

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "files_checked": len(files),
    }


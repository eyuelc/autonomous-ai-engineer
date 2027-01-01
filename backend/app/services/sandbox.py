
import subprocess
import tempfile
import shutil
import uuid

from pathlib import Path


DOCKER_IMAGE = "autonomous-ai-sandbox:latest"
FRONTEND_DOCKER_IMAGE = "autonomous-ai-sandbox:node22"


def execute_project(
    project_path: str,
    timeout: int = 60
) -> dict:

    project_dir = Path(project_path).resolve()

    if not project_dir.exists() or not project_dir.is_dir():
        raise ValueError("Project directory does not exist")

    tests_dir = project_dir / "tests"

    if not tests_dir.exists():
        raise ValueError("Project has no tests directory")

    container_name = f"ai-sandbox-{uuid.uuid4().hex[:12]}"

    def run_docker(command, command_timeout=30):
        return subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=command_timeout
        )

    try:
        with tempfile.TemporaryDirectory() as temp_dir:

            sandbox_dir = Path(temp_dir) / "project"

            shutil.copytree(
                project_dir,
                sandbox_dir,
                ignore=shutil.ignore_patterns(
                    ".venv",
                    "__pycache__",
                    "*.pyc",
                    ".git",
                    "*.db",
                    ".pytest_cache"
                )
            )

            create_command = [
                "docker", "create",
                "--name", container_name,
                "--network=none",
                "--memory=512m",
                "--cpus=1",
                "--pids-limit=128",
                "--tmpfs",
                "/tmp:rw,nosuid,size=128m,uid=10001,gid=10001",
                "--cap-drop=ALL",
                "--cap-add=CHOWN",
                "--security-opt=no-new-privileges",
                DOCKER_IMAGE,
                "python",
                "-c",
                "import time; time.sleep(3600)"
            ]

            created = run_docker(create_command)

            if created.returncode != 0:
                return {
                    "success": False,
                    "exit_code": created.returncode,
                    "stdout": "",
                    "stderr": created.stderr
                }

            started = run_docker([
                "docker", "start", container_name
            ])

            if started.returncode != 0:
                return {
                    "success": False,
                    "exit_code": started.returncode,
                    "stdout": "",
                    "stderr": started.stderr
                }

            copied = run_docker([
                "docker", "cp",
                str(sandbox_dir),
                f"{container_name}:/opt/project"
            ])

            if copied.returncode != 0:
                return {
                    "success": False,
                    "exit_code": copied.returncode,
                    "stdout": copied.stdout,
                    "stderr": copied.stderr
                }

            executed = run_docker([
                "docker", "exec",
                "-w", "/tmp",
                "-e", "PYTHONPATH=/opt/project",
                "-e", "PYTHONDONTWRITEBYTECODE=1",
                container_name,
                "python", "-B", "-m", "pytest",
                "-q",
                "-p", "no:cacheprovider",
                "/opt/project/tests"
            ], command_timeout=timeout)

            return {
                "success": executed.returncode == 0,
                "exit_code": executed.returncode,
                "stdout": executed.stdout,
                "stderr": executed.stderr
            }

    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "exit_code": None,
            "stdout": "",
            "stderr": "Execution timed out"
        }

    except FileNotFoundError:
        raise RuntimeError("Docker executable was not found")

    finally:
        try:
            run_docker([
                "docker", "rm", "-f", container_name
            ])
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass


def execute_frontend_build(
    project_path: str,
    timeout: int = 300
) -> dict:
    """
    Install frontend dependencies and verify the production build
    inside an isolated Docker container.

    Supports projects containing a frontend/ directory or
    a frontend project directly at the supplied project path.
    """

    project_dir = Path(project_path).resolve()

    if not project_dir.exists() or not project_dir.is_dir():
        raise ValueError("Project directory does not exist")

    frontend_dir = project_dir / "frontend"

    if not frontend_dir.is_dir():
        frontend_dir = project_dir

    if not (frontend_dir / "package.json").is_file():
        raise ValueError("Frontend package.json was not found")

    container_name = f"frontend-build-{uuid.uuid4().hex[:12]}"

    def run_docker(command, command_timeout=30):
        return subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=command_timeout
        )

    try:
        with tempfile.TemporaryDirectory() as temp_dir:

            sandbox_dir = Path(temp_dir) / "project"

            shutil.copytree(
                frontend_dir,
                sandbox_dir,
                ignore=shutil.ignore_patterns(
                    "node_modules",
                    "dist",
                    ".git",
                    ".env",
                    ".env.*",
                    "*.log"
                )
            )

            # Create the container with restricted ownership capability.
            created = run_docker([
                "docker", "create",
                "--name", container_name,
                "--network=bridge",
                "--memory=1536m",
                "--cpus=1",
                "--pids-limit=128",
                "--tmpfs",
                "/tmp:rw,nosuid,size=256m,uid=10001,gid=10001",
                "--cap-drop=ALL",
                "--cap-add=CHOWN",
                "--security-opt=no-new-privileges",
                "--user=0:0",
                FRONTEND_DOCKER_IMAGE,
                "python",
                "-c",
                "import time; time.sleep(3600)"
            ])

            if created.returncode != 0:
                return {
                    "success": False,
                    "stage": "container_creation",
                    "stdout": created.stdout,
                    "stderr": created.stderr
                }

            started = run_docker([
                "docker", "start", container_name
            ])

            if started.returncode != 0:
                return {
                    "success": False,
                    "stage": "container_start",
                    "stdout": started.stdout,
                    "stderr": started.stderr
                }

            # Copy frontend into the container.
            copied = run_docker([
                "docker", "cp",
                str(sandbox_dir),
                f"{container_name}:/opt/project"
            ])

            if copied.returncode != 0:
                return {
                    "success": False,
                    "stage": "project_copy",
                    "stdout": copied.stdout,
                    "stderr": copied.stderr
                }

            # Give the non-root sandbox user ownership of copied files.
            ownership = run_docker([
                "docker", "exec",
                "--user", "0:0",
                container_name,
                "chown", "-R",
                "10001:10001",
                "/opt/project/project"
            ])

            if ownership.returncode != 0:
                return {
                    "success": False,
                    "stage": "ownership",
                    "stdout": ownership.stdout,
                    "stderr": ownership.stderr
                }

            # Install dependencies as the non-root sandbox user.
            install = run_docker([
                "docker", "exec",
                "--user", "10001:10001",
                "-w", "/opt/project/project",
                container_name,
                "npm", "install",
                "--no-audit",
                "--no-fund"
            ], command_timeout=timeout)

            if install.returncode != 0:
                return {
                    "success": False,
                    "stage": "npm_install",
                    "exit_code": install.returncode,
                    "install_stdout": install.stdout,
                    "install_stderr": install.stderr
                }

            # Run production build as the non-root sandbox user.
            build = run_docker([
                "docker", "exec",
                "--user", "10001:10001",
                "-w", "/opt/project/project",
                container_name,
                "npm", "run", "build"
            ], command_timeout=timeout)

            return {
                "success": build.returncode == 0,
                "stage": "completed" if build.returncode == 0 else "npm_build",
                "exit_code": build.returncode,
                "install_stdout": install.stdout,
                "install_stderr": install.stderr,
                "build_stdout": build.stdout,
                "build_stderr": build.stderr
            }

    except subprocess.TimeoutExpired as error:
        return {
            "success": False,
            "stage": "timeout",
            "exit_code": None,
            "stdout": error.stdout or "",
            "stderr": "Frontend build execution timed out"
        }

    except FileNotFoundError:
        raise RuntimeError("Docker executable was not found")

    finally:
        try:
            run_docker([
                "docker", "rm", "-f", container_name
            ])
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass

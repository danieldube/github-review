"""Install a built wheel and exercise its standalone console script."""

import os
import subprocess
import sys
import venv
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile


def main(wheel: Path) -> None:
    wheel = wheel.resolve(strict=True)
    canonical = Path(__file__).resolve().parents[2] / "skills"
    prefix = "github_workflow_skills/skills/"
    expected = {
        path.relative_to(canonical).as_posix(): path.read_bytes()
        for path in canonical.rglob("*")
        if path.is_file()
    }
    with ZipFile(wheel) as artifact:
        actual = {
            name.removeprefix(prefix): artifact.read(name)
            for name in artifact.namelist()
            if name.startswith(prefix)
        }
    assert actual == expected, "The wheel skills differ from the canonical tree"

    with TemporaryDirectory(prefix="github-workflow-skills-wheel-") as directory:
        root = Path(directory)
        environment = root / "venv"
        venv.EnvBuilder(with_pip=True).create(environment)
        windows = os.name == "nt"
        executables = environment / ("Scripts" if windows else "bin")
        python = executables / ("python.exe" if windows else "python")
        cli = executables / (
            "github-workflow-skills.exe" if windows else "github-workflow-skills"
        )
        isolated_env = os.environ.copy()
        isolated_env.pop("PYTHONPATH", None)
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        subprocess.run(
            [python, "-m", "pip", "install", "--no-index", "--no-deps", wheel],
            cwd=root,
            env=isolated_env,
            check=True,
        )
        legacy_cli = executables / ("pr-review.exe" if windows else "pr-review")
        assert not legacy_cli.exists(), "The wheel installed the old command"
        subprocess.run([cli, "validate"], cwd=root, env=isolated_env, check=True)
        subprocess.run(
            [python, "-m", "github_workflow_skills", "validate"],
            cwd=root,
            env=isolated_env,
            check=True,
        )
        skills = root / ".agents" / "skills"
        for action in ("install", "status", "install", "uninstall"):
            subprocess.run(
                [cli, action, "--scope", "repo"], cwd=root, env=isolated_env, check=True
            )
            if action == "uninstall":
                assert list(skills.iterdir()) == []
            else:
                for filename, data in expected.items():
                    assert (skills / filename).read_bytes() == data


if __name__ == "__main__":
    main(Path(sys.argv[1]))

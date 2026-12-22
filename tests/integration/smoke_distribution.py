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
    canonical = Path(__file__).resolve().parents[2] / "skills" / "review-pr"
    with ZipFile(wheel) as artifact:
        prefix = "professional_pr_review/skills/review-pr/"
        expected = {
            prefix + path.relative_to(canonical).as_posix(): path.read_bytes()
            for path in canonical.rglob("*")
            if path.is_file()
        }
        actual = {
            name: artifact.read(name)
            for name in artifact.namelist()
            if name.startswith(prefix)
        }
        assert actual == expected, "The wheel skill differs from the canonical tree"

    with TemporaryDirectory(prefix="pr-review-wheel-") as directory:
        root = Path(directory)
        environment = root / "venv"
        venv.EnvBuilder(with_pip=True).create(environment)
        windows = os.name == "nt"
        executables = environment / ("Scripts" if windows else "bin")
        python = executables / ("python.exe" if windows else "python")
        cli = executables / ("pr-review.exe" if windows else "pr-review")
        isolated_env = os.environ.copy()
        isolated_env.pop("PYTHONPATH", None)
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        subprocess.run(
            [python, "-m", "pip", "install", "--no-index", "--no-deps", wheel],
            cwd=root,
            env=isolated_env,
            check=True,
        )
        subprocess.run([cli, "validate"], cwd=root, env=isolated_env, check=True)
        for action in ("install", "status", "update", "uninstall"):
            subprocess.run(
                [cli, action, "--scope", "repo"], cwd=root, env=isolated_env, check=True
            )
            target = root / ".agents" / "skills" / "review-pr"
            if action != "uninstall":
                for filename, data in expected.items():
                    assert (target / filename.removeprefix(prefix)).read_bytes() == data
            else:
                assert not target.exists()


if __name__ == "__main__":
    main(Path(sys.argv[1]))

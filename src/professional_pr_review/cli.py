"""Command-line entrypoint."""

import argparse
import os
import subprocess
import sys
from pathlib import Path

from .bundle import SKILL_REFERENCES, ReviewSkillError, load_bundle
from .deployment import Installation


def _repository(directory: Path) -> Path:
    try:
        result = subprocess.run(
            ["git", "-C", str(directory), "rev-parse", "--show-toplevel"],
            check=True,
            capture_output=True,
        )
    except FileNotFoundError as error:
        raise ReviewSkillError("Git is required for repository scope") from error
    except subprocess.CalledProcessError as error:
        raise ReviewSkillError(f"No Git working tree at {directory}") from error
    # Git emits one record terminator. On POSIX, CR and LF can both be path bytes.
    if os.name == "nt":
        root = result.stdout.removesuffix(b"\n").removesuffix(b"\r").decode("utf-8")
    else:
        root = os.fsdecode(result.stdout.removesuffix(b"\n"))
    return Path(root).resolve(strict=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="pr-review", description="Manage the portable GitHub PR Agent Skills."
    )
    commands = parser.add_subparsers(dest="action", required=True)
    for action, description in {
        "install": "Install both bundled skills or refresh a managed installation",
        "uninstall": "Remove an intact managed installation",
        "status": "Show installed and available versions",
    }.items():
        command = commands.add_parser(action, help=description, description=description)
        command.add_argument(
            "--scope",
            choices=("personal", "repo"),
            default="personal",
            help="Installation scope (default: personal)",
        )
        command.add_argument(
            "--repo",
            type=Path,
            help="Path inside the Git working tree (requires --scope repo)",
        )
    commands.add_parser("validate", help="Validate the bundled skills")
    options = parser.parse_args(argv)
    if (
        options.action != "validate"
        and options.repo is not None
        and options.scope != "repo"
    ):
        parser.error("--repo requires --scope repo")

    try:
        available = (
            {name: load_bundle(name) for name in SKILL_REFERENCES}
            if options.action != "uninstall"
            else None
        )
        if options.action == "validate":
            assert available is not None
            for bundle in available.values():
                print(
                    f"Validated {bundle.name} {bundle.version} ({len(bundle.files)} files)"
                )
            return 0
        base = (
            Path.home().resolve()
            if options.scope == "personal"
            else _repository(options.repo or Path.cwd())
        )
        installation = Installation(base)
        if options.action == "status":
            assert available is not None
            print(installation.status(available))
        else:
            print(installation.mutate(options.action, available))
    except (ReviewSkillError, OSError, ValueError) as error:
        print(f"pr-review: {error}", file=sys.stderr)
        return 1
    return 0

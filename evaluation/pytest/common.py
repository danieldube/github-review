"""Shared GitHub and artifact operations for the evaluation."""

import hashlib
import json
import os
import re
import subprocess
import tempfile
from collections.abc import Iterator
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
UPSTREAM = "pytest-dev/pytest"
TARGET = "danieldube/pytest-review-evaluation"


class EvaluationError(RuntimeError):
    """An evaluation prerequisite or invariant failed."""


def run(
    *command: str,
    cwd: Path = HERE,
    input_text: str | None = None,
    timeout: int = 180,
) -> str:
    try:
        result = subprocess.run(
            command,
            cwd=cwd,
            input=input_text,
            capture_output=True,
            text=True,
            timeout=timeout,
            env={
                **os.environ,
                "GH_HOST": "github.com",
                "GH_PROMPT_DISABLED": "1",
                "GIT_TERMINAL_PROMPT": "0",
            },
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise EvaluationError(f"{command[0]} failed: {error}") from error
    if result.returncode:
        raise EvaluationError(
            f"{command[0]} exited {result.returncode}: {result.stderr.strip()}"
        )
    return result.stdout


def api(endpoint: str, *args: str) -> Any:
    return json.loads(run("gh", "api", "--hostname", "github.com", *args, endpoint))


def paginated_json(endpoint: str, *args: str) -> Iterator[Any]:
    output = run("gh", "api", "--hostname", "github.com", "--paginate", *args, endpoint)
    decoder = json.JSONDecoder()
    while output.strip():
        page, end = decoder.raw_decode(output.lstrip())
        output = output.lstrip()[end:]
        yield page


def pages(endpoint: str, *, key: str | None = None) -> list[dict[str, Any]]:
    return [
        item
        for page in paginated_json(endpoint)
        for item in (page[key] if key else page)
    ]


def private_target() -> int:
    repo = api(f"repos/{TARGET}")
    if repo["full_name"] != TARGET or repo["private"] is not True:
        raise EvaluationError(f"Expected a private repository at {TARGET}")
    repository_id: int = repo["id"]
    return repository_id


def load_cases() -> list[dict[str, Any]]:
    cases: list[dict[str, Any]] = read_json(HERE / "cases.json")
    return cases


def read_json(path: Path) -> Any:
    return json.loads(path.read_text())


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, delete=False
    ) as file:
        temporary = Path(file.name)
        file.write(text)
    try:
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def write_json(path: Path, data: Any) -> None:
    write_text(path, json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def diff_fingerprint(diff: str) -> str:
    """Ignore presentation-only blob abbreviations and hunk labels."""
    lines = []
    for line in diff.split("\n"):
        line = re.sub(
            r"^index ([a-f0-9]{7})[a-f0-9]*\.\.([a-f0-9]{7})[a-f0-9]*(?= |$)",
            r"index \1..\2",
            line,
        )
        line = re.sub(r"^(@@ -[0-9,]+ \+[0-9,]+ @@).*$", r"\1", line)
        lines.append(line)
    return hashlib.sha256("\n".join(lines).encode()).hexdigest()

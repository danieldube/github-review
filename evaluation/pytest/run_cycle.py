"""Run a same-account evaluation cycle in fresh interactive Air sessions."""

import argparse
import shlex
import subprocess
import sys
from pathlib import Path
from typing import Any

from common import (
    HERE,
    RESULTS,
    TARGET,
    EvaluationError,
    api,
    private_target,
    read_json,
    run,
)
from evaluate import by_reviewer, collect, latest_review_summary, same_account_complete


def isolated_checkout(path: Path) -> Path:
    checkout = Path(
        run("git", "rev-parse", "--show-toplevel", cwd=path).strip()
    ).resolve()
    project = HERE.parent.parent
    if checkout.is_relative_to(project) or project.is_relative_to(checkout):
        raise EvaluationError(
            "Use a separate target clone outside the evaluation project"
        )
    origin = (
        run("git", "remote", "get-url", "origin", cwd=checkout)
        .strip()
        .removesuffix(".git")
    )
    if origin not in {
        f"https://github.com/{TARGET}",
        f"git@github.com:{TARGET}",
        f"ssh://git@github.com/{TARGET}",
    }:
        raise EvaluationError(f"Checkout origin must point to {TARGET}")
    return checkout


def target_snapshot(mapped: dict[str, Any], login: str) -> dict[str, Any]:
    snapshot = collect(mapped["target_pr"], login, include_threads=True)
    pr = snapshot["pr"]
    if (
        pr["state"] != "open"
        or not by_reviewer(pr, login)
        or pr["head"]["repo"]["id"] != mapped["repository_id"]
        or pr["base"]["repo"]["id"] != mapped["repository_id"]
        or pr["base"]["sha"] != mapped["base"]
        or (mapped.get("head_ref") and pr["head"]["ref"] != mapped["head_ref"])
    ):
        raise EvaluationError(
            "Expected the mapped, open PR authored by the authenticated account"
        )
    return snapshot


def replies_to_threads(
    snapshot: dict[str, Any], threads: list[str], since: str
) -> set[int]:
    finding_ids = {
        item["id"] for item in snapshot["inline"] if item.get("node_id") in threads
    }
    return {
        item["id"]
        for item in snapshot["inline"]
        if item.get("in_reply_to_id") in finding_ids and item["created_at"] >= since
    }


def launch(command: list[str], checkout: Path, prompt: str) -> None:
    try:
        # Keep the terminal attached for the skill's explicit publication confirmation.
        result = subprocess.run([*command, prompt], cwd=checkout, check=False)
    except OSError as error:
        raise EvaluationError(f"Could not launch {command[0]}: {error}") from error
    if result.returncode:
        raise EvaluationError(f"{command[0]} exited with status {result.returncode}")


def review_prompt(url: str) -> str:
    return (
        f"Use the $review-pr skill to review {url} in this evaluation session. "
        "The PR author and reviewer use the same GitHub account. "
        "Submit a COMMENTED review on the verified current head if publication is approved. "
        "Keep all substantive approval conditions and the normal publication confirmation. "
        "Explain the decision and validation results in the review summary."
    )


def cycle(
    mapped: dict[str, Any],
    login: str,
    checkout: Path,
    command: list[str],
    max_sessions: int,
) -> bool:
    url = f"https://github.com/{TARGET}/pull/{mapped['target_pr']}"
    snapshot = target_snapshot(mapped, login)
    for _ in range(max_sessions):
        if same_account_complete(snapshot, login):
            return True
        latest = latest_review_summary(snapshot, login)
        head = snapshot["pr"]["head"]["sha"]
        open_threads = snapshot["open_thread_ids"]
        needs_changes = (
            latest.get("commit_id") == head
            and latest.get("state") == "COMMENTED"
            and open_threads
            and not replies_to_threads(snapshot, open_threads, latest["submitted_at"])
        )
        if needs_changes:
            launch(
                command,
                checkout,
                f"Use the $address-review skill for the open review threads on {url}. "
                "The PR author and reviewer share this GitHub account. Preserve the normal "
                "publication confirmation. Publish justified fixes and replies after confirmation. "
                "The runner will start the next review session after verifying progress.",
            )
        else:
            launch(command, checkout, review_prompt(url))

        snapshot = target_snapshot(mapped, login)
        if needs_changes:
            progressed = (
                snapshot["pr"]["head"]["sha"] != head
                or replies_to_threads(snapshot, open_threads, latest["submitted_at"])
                or snapshot["open_thread_ids"] != open_threads
            )
        else:
            published = latest_review_summary(snapshot, login)
            progressed = published.get("id") != latest.get("id")
        if not progressed:
            print("Paused. No new review or author progress was verified on GitHub.")
            return False
    if same_account_complete(snapshot, login):
        return True
    print("Paused at the session limit. Rerun to continue from GitHub state.")
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pr", type=int, help="Target PR number printed by setup.py")
    parser.add_argument(
        "--checkout", type=Path, required=True, help="Separate clone of the target"
    )
    parser.add_argument(
        "--agent-command",
        default="air agents run codex --",
        help="Interactive agent launcher",
    )
    parser.add_argument(
        "--judge-command",
        help="Independent judge command to refresh the evaluation report",
    )
    parser.add_argument(
        "--max-sessions",
        type=int,
        default=8,
        help="Limit on agent launches per invocation",
    )
    args = parser.parse_args()
    command = shlex.split(args.agent_command)
    if not command or args.max_sessions < 1:
        parser.error("Provide an agent command and a positive session limit")
    checkout = isolated_checkout(args.checkout)
    repository_id = private_target()
    mapping_path = RESULTS / "mapping.json"
    mapping = read_json(mapping_path) if mapping_path.exists() else {}
    mapped = next(
        (
            item
            for item in mapping.values()
            if item.get("status") == "ready"
            and item["target_pr"] == args.pr
            and item.get("repository_id") == repository_id
        ),
        None,
    )
    if mapped is None:
        raise EvaluationError(
            f"PR #{args.pr} has no verified mapping. Run setup.py first."
        )
    login = api("user")["login"]
    completed = cycle(mapped, login, checkout, command, args.max_sessions)
    if completed:
        print(
            f"PR #{args.pr} has a submitted review on the current head and no open threads."
        )
    if args.judge_command:
        print(
            run(
                sys.executable,
                str(HERE / "evaluate.py"),
                "--reviewer",
                login,
                "--same-account",
                "--judge-command",
                args.judge_command,
                timeout=3600,
            ).strip()
        )
    return 0 if completed else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (EvaluationError, OSError, ValueError) as error:
        sys.exit(str(error))

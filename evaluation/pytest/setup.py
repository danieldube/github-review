"""Publish verified, blinded reproductions in the private evaluation repository."""

import re
import sys
import tempfile
from pathlib import Path
from typing import Any

from common import (
    RESULTS,
    TARGET,
    UPSTREAM,
    EvaluationError,
    api,
    diff_fingerprint,
    load_cases,
    pages,
    private_target,
    read_json,
    run,
    write_json,
)

MAPPING = RESULTS / "mapping.json"
DIFF_MEDIA = "Accept: application/vnd.github.diff"


class HistoricalRevisionUnavailable(EvaluationError):
    """The historical comparison could not be established."""


def refs(case: dict[str, Any]) -> tuple[str, str]:
    stem = f"evaluation/case-{case['head'][:12]}"
    return f"{stem}-base", f"{stem}-head"


def verify_review(case: dict[str, Any], review: Any, comments: Any) -> None:
    if review["commit_id"] != case["head"] or not review["submitted_at"]:
        raise HistoricalRevisionUnavailable(
            "Review is not submitted on the pinned head"
        )
    by_id = {comment["id"]: comment for comment in comments}
    for finding in case["expected"]:
        if not finding["comments"]:
            raise HistoricalRevisionUnavailable(
                f"{finding['id']} lacks review evidence"
            )
        for identifier in finding["comments"]:
            comment = by_id.get(identifier)
            if (
                not comment
                or comment["pull_request_review_id"] != case["review"]
                or comment["original_commit_id"] != case["head"]
                or not comment["body"].strip()
            ):
                raise HistoricalRevisionUnavailable(
                    f"Missing original review comment {identifier}"
                )


def reviewed_title(
    current: str, submitted_at: str, timeline: list[dict[str, Any]]
) -> str:
    renames = sorted(
        (event for event in timeline if event["event"] == "renamed"),
        key=lambda event: event["created_at"],
    )
    for event in renames:
        if event["created_at"] > submitted_at:
            title: str = event["rename"]["from"]
            return title
    return current


def upstream_diff(case: dict[str, Any], repo: Path) -> tuple[str, str]:
    prefix = f"repos/{UPSTREAM}/pulls/{case['pr']}"
    pr = api(prefix)
    review = api(f"{prefix}/reviews/{case['review']}")
    comments = pages(f"{prefix}/reviews/{case['review']}/comments?per_page=100")
    verify_review(case, review, comments)
    base, head, merge_base = (case[key] for key in ("base", "head", "merge_base"))
    if any(not re.fullmatch(r"[a-f0-9]{40}", sha) for sha in (base, head, merge_base)):
        raise HistoricalRevisionUnavailable("Historical refs must be full commit SHAs")
    comparison = f"repos/{UPSTREAM}/compare/{base}...{head}"
    source = api(comparison)
    if source["merge_base_commit"]["sha"] != merge_base:
        raise HistoricalRevisionUnavailable(
            "GitHub historical merge base differs from the reference"
        )
    paths = {
        path
        for file in source["files"]
        for path in (file["filename"], file.get("previous_filename"))
    }
    if any(comment["path"] not in paths for comment in comments):
        raise HistoricalRevisionUnavailable(
            "Historical comparison is missing a review anchor path"
        )
    # Use a fresh bare store outside the project checkout. Fetch exact objects, never check out or run pytest.
    git(repo, "fetch", "--no-tags", f"https://github.com/{UPSTREAM}.git", base, head)
    if git(repo, "merge-base", "--all", base, head).strip() != merge_base:
        raise HistoricalRevisionUnavailable(
            "Local historical merge base differs from the reference"
        )
    diff = run("gh", "api", "--hostname", "github.com", "-H", DIFF_MEDIA, comparison)
    local = git(
        repo,
        "diff",
        "--no-ext-diff",
        "--no-textconv",
        "--no-color",
        "-M",
        f"{base}...{head}",
    )
    if not diff or diff_fingerprint(local) != diff_fingerprint(diff):
        raise HistoricalRevisionUnavailable(
            "Upstream GitHub diff and local historical diff differ"
        )
    timeline = pages(f"repos/{UPSTREAM}/issues/{case['pr']}/timeline?per_page=100")
    title = reviewed_title(pr["title"], review["submitted_at"], timeline)
    return case.get("title", title), diff


def git(repo: Path, *args: str) -> str:
    return run(
        "git", "-c", "core.abbrev=7", "-c", "diff.algorithm=myers", *args, cwd=repo
    )


def find_pr(base_ref: str, head_ref: str) -> dict[str, Any] | None:
    owner = TARGET.split("/")[0]
    matches = pages(
        f"repos/{TARGET}/pulls?state=all&head={owner}:{head_ref}&base={base_ref}&per_page=100"
    )
    if len(matches) > 1:
        raise EvaluationError("Multiple PRs use the evaluation branches")
    return matches[0] if matches else None


def publish(
    case: dict[str, Any],
    repo: Path,
    title: str,
    diff: str,
    previous: Any,
    repository_id: int,
) -> dict[str, Any]:
    base_ref, head_ref = refs(case)
    if previous:
        head_ref = previous.get("head_ref", head_ref)
    base, head = case["base"], case["head"]
    if private_target() != repository_id:
        raise EvaluationError("Target repository changed during setup")
    pr = find_pr(base_ref, head_ref)
    if pr is None:
        if previous and previous.get("target_pr"):
            raise EvaluationError("Previously mapped pull request is missing")
        protocol = run(
            "gh", "config", "get", "git_protocol", "--host", "github.com"
        ).strip()
        auth: tuple[str, ...]
        if protocol == "ssh":
            remote = f"git@github.com:{TARGET}.git"
            auth = (
                "-c",
                "core.sshCommand=ssh -o BatchMode=yes -o StrictHostKeyChecking=yes",
            )
        else:
            remote = f"https://github.com/{TARGET}.git"
            auth = (
                "-c",
                "credential.helper=",
                "-c",
                "credential.helper=!gh auth git-credential",
            )
        leases, refspecs = [], []
        for branch, sha in ((base_ref, base), (head_ref, head)):
            ref = f"refs/heads/{branch}"
            existing = git(repo, *auth, "ls-remote", "--refs", remote, ref).split()
            if existing and existing[0] != sha:
                raise EvaluationError(
                    f"Existing branch {branch} differs from its pinned revision"
                )
            if not existing:
                leases.append(f"--force-with-lease={ref}:")
                refspecs.append(f"{sha}:{ref}")
        if refspecs:
            git(repo, *auth, "push", "--atomic", *leases, remote, *refspecs)
        pr = api(
            f"repos/{TARGET}/pulls",
            "-X",
            "POST",
            "-F",
            "maintainer_can_modify=false",
            "-f",
            f"base={base_ref}",
            "-f",
            f"head={head_ref}",
            "-f",
            f"title={title}",
            "-f",
            f"body={case['description']}",
        )
    if (
        pr["base"]["repo"]["id"] != repository_id
        or pr["head"]["repo"]["id"] != repository_id
        or pr["base"]["sha"] != base
        or pr["title"] != title
        or (pr["body"] or "") != case["description"]
        or (previous and previous.get("target_pr", pr["number"]) != pr["number"])
    ):
        raise EvaluationError("Existing PR differs from the pinned evaluation PR")
    if pr["head"]["sha"] == head:
        endpoint = f"repos/{TARGET}/pulls/{pr['number']}"
    elif previous and previous.get("target_pr") == pr["number"]:
        endpoint = f"repos/{TARGET}/compare/{base}...{head}"
    else:
        raise EvaluationError(
            "Existing unmapped PR has moved from the initial revision"
        )
    target_diff = run(
        "gh", "api", "--hostname", "github.com", "-H", DIFF_MEDIA, endpoint
    )
    if diff_fingerprint(target_diff) != diff_fingerprint(diff):
        raise EvaluationError(
            "Target GitHub diff differs from upstream historical diff"
        )
    return {
        "repository_id": repository_id,
        "status": "ready",
        "target_pr": pr["number"],
        "head_ref": head_ref,
        "url": pr["html_url"],
        "title": title,
        "base": base,
        "head": head,
        "diff_sha256": diff_fingerprint(diff),
    }


def main() -> int:
    try:
        repository_id = private_target()
        stored = read_json(MAPPING) if MAPPING.exists() else {}
        mapping = {
            key: value
            for key, value in stored.items()
            if value.get("repository_id") == repository_id
        }
    except (EvaluationError, ValueError) as error:
        print(f"Setup stopped: {error}", file=sys.stderr)
        return 1
    failed = False
    with tempfile.TemporaryDirectory(prefix="pytest-review-") as directory:
        repo = Path(directory)
        git(repo, "init", "--bare", "--quiet")
        for case in load_cases():
            key = str(case["pr"])
            previous = mapping.get(key)
            try:
                title, diff = upstream_diff(case, repo)
            except EvaluationError as error:
                reason = str(error)
                print(f"Upstream #{key}: skipped ({reason})", file=sys.stderr)
                if not previous or previous["status"] != "ready":
                    mapping[key] = {
                        "repository_id": repository_id,
                        "status": "skipped",
                        "reason": reason,
                    }
                    write_json(MAPPING, mapping)
                continue
            try:
                mapping[key] = publish(case, repo, title, diff, previous, repository_id)
                write_json(MAPPING, mapping)
                print(f"Target #{mapping[key]['target_pr']} — {mapping[key]['url']}")
            except EvaluationError as error:
                failed = True
                print(f"Upstream #{key}: publication failed ({error})", file=sys.stderr)
    return int(failed)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (EvaluationError, ValueError, OSError) as error:
        sys.exit(str(error))

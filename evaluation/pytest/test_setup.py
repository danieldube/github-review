from pathlib import Path
from typing import Any

import pytest
import setup
from common import TARGET, EvaluationError, diff_fingerprint, read_json, write_json

REPOSITORY_ID = 456
BASE = "a" * 40
HEAD = "b" * 40
DIFF = """diff --git a/a.py b/a.py
index aaaaaaa..bbbbbbb 100644
--- a/a.py
+++ b/a.py
@@ -1 +1 @@ function
-old
+new
"""
CASE = {
    "pr": 100,
    "review": 20,
    "base": BASE,
    "head": HEAD,
    "description": "Original description",
    "expected": [{"id": "test", "comments": [10]}],
}


def test_diff_fingerprint_ignores_only_presentation() -> None:
    display = DIFF.replace("aaaaaaa..bbbbbbb", "aaaaaaaaaaa..bbbbbbbbbbb").replace(
        "function", "class"
    )
    assert diff_fingerprint(display) == diff_fingerprint(DIFF)
    for old, new in (("+new", "+other"), ("100644", "100755"), ("-1 +1", "-2 +2")):
        assert diff_fingerprint(DIFF.replace(old, new)) != diff_fingerprint(DIFF)


def test_reference_must_belong_to_review_and_historical_commit() -> None:
    review = {"commit_id": HEAD, "submitted_at": "2025-01-01T10:00:00Z"}
    comment = {
        "id": 10,
        "pull_request_review_id": 20,
        "original_commit_id": HEAD,
        "body": "Finding",
    }
    setup.verify_review(CASE, review, [comment])
    with pytest.raises(setup.HistoricalRevisionUnavailable, match="comment 10"):
        setup.verify_review(CASE, review, [{**comment, "original_commit_id": BASE}])


def example_pr(head: str = HEAD) -> dict[str, Any]:
    return {
        "number": 123,
        "html_url": f"https://github.com/{TARGET}/pull/123",
        "base": {"sha": BASE, "repo": {"id": REPOSITORY_ID, "full_name": TARGET}},
        "head": {"sha": head, "repo": {"id": REPOSITORY_ID, "full_name": TARGET}},
        "title": "Original title",
        "body": "Original description",
    }


def test_create_and_reuse_without_exposing_reference(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    requests: list[tuple[str, ...]] = []
    pushes: list[tuple[str, ...]] = []
    monkeypatch.setattr(setup, "private_target", lambda: REPOSITORY_ID)
    monkeypatch.setattr(setup, "find_pr", lambda *args: None)

    def cli(*args: str) -> str:
        return "ssh\n" if args[1] == "config" else DIFF

    def git(repo: Path, *args: str) -> str:
        if "push" in args:
            pushes.append(args)
        return ""

    def api(*args: str) -> dict[str, Any]:
        requests.append(args)
        return example_pr()

    monkeypatch.setattr(setup, "run", cli)
    monkeypatch.setattr(setup, "git", git)
    monkeypatch.setattr(setup, "api", api)
    mapped = setup.publish(CASE, tmp_path, "Original title", DIFF, None, REPOSITORY_ID)
    assert mapped["target_pr"] == 123
    assert mapped["repository_id"] == REPOSITORY_ID
    assert len(pushes) == 1
    assert "--atomic" in pushes[0]
    assert f"git@github.com:{TARGET}.git" in pushes[0]
    assert requests[0][-2:] == ("-f", "body=Original description")
    assert all("expected" not in arg and "upstream" not in arg for arg in requests[0])

    monkeypatch.setattr(setup, "find_pr", lambda *args: example_pr())
    assert (
        setup.publish(CASE, tmp_path, "Original title", DIFF, mapped, REPOSITORY_ID)
        == mapped
    )
    assert len(pushes) == len(requests) == 1


def test_private_check_precedes_any_publication(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    def rejected() -> None:
        raise EvaluationError("Expected private repository")

    monkeypatch.setattr(setup, "private_target", rejected)
    monkeypatch.setattr(
        setup, "find_pr", lambda *args: pytest.fail("unexpected GitHub request")
    )
    with pytest.raises(EvaluationError, match="private"):
        setup.publish(CASE, tmp_path, "Original title", DIFF, None, REPOSITORY_ID)


def test_target_diff_mismatch_is_rejected(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(setup, "private_target", lambda: REPOSITORY_ID)
    monkeypatch.setattr(setup, "find_pr", lambda *args: example_pr())
    monkeypatch.setattr(setup, "run", lambda *args: DIFF.replace("+new", "+different"))
    with pytest.raises(EvaluationError, match="diff differs"):
        setup.publish(CASE, tmp_path, "Original title", DIFF, None, REPOSITORY_ID)


def test_title_comes_from_review_time() -> None:
    timeline = [
        {"event": "renamed", "created_at": "2025-02-01", "rename": {"from": "First"}},
        {
            "event": "renamed",
            "created_at": "2025-04-01",
            "rename": {"from": "Reviewed"},
        },
    ]
    assert setup.reviewed_title("Current", "2025-03-01", timeline[::-1]) == "Reviewed"
    assert setup.reviewed_title("Current", "2025-05-01", timeline) == "Current"


@pytest.mark.parametrize("old_identity", [{}, {"repository_id": 321}])
def test_setup_ignores_mapping_from_recreated_repository(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, old_identity: dict[str, int]
) -> None:
    mapping = tmp_path / "mapping.json"
    write_json(mapping, {"100": {"status": "ready", "target_pr": 1, **old_identity}})
    monkeypatch.setattr(setup, "MAPPING", mapping)
    monkeypatch.setattr(setup, "private_target", lambda: REPOSITORY_ID)
    monkeypatch.setattr(setup, "load_cases", lambda: [CASE])
    monkeypatch.setattr(setup, "git", lambda *_args: "")
    monkeypatch.setattr(setup, "upstream_diff", lambda *_args: ("Original title", DIFF))

    def publish(
        case: dict[str, Any],
        repo: Path,
        title: str,
        diff: str,
        previous: Any,
        repository_id: int,
    ) -> dict[str, Any]:
        assert previous is None
        assert repository_id == REPOSITORY_ID
        return {
            "repository_id": repository_id,
            "status": "ready",
            "target_pr": 2,
            "url": "url",
        }

    monkeypatch.setattr(setup, "publish", publish)
    assert setup.main() == 0
    assert read_json(mapping)["100"]["target_pr"] == 2


def test_missing_pr_in_same_repository_is_still_reported(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(setup, "private_target", lambda: REPOSITORY_ID)
    monkeypatch.setattr(setup, "find_pr", lambda *_args: None)
    with pytest.raises(
        EvaluationError, match="Previously mapped pull request is missing"
    ):
        setup.publish(
            CASE, tmp_path, "Original title", DIFF, {"target_pr": 1}, REPOSITORY_ID
        )


def test_setup_reuses_the_mapped_replacement_branch(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    base_ref, original_head_ref = setup.refs(CASE)
    replacement_head_ref = f"{original_head_ref}-retry-1"
    monkeypatch.setattr(setup, "private_target", lambda: REPOSITORY_ID)
    monkeypatch.setattr(setup, "run", lambda *_args: DIFF)

    def find_pr(base: str, head: str) -> dict[str, Any]:
        assert (base, head) == (base_ref, replacement_head_ref)
        return example_pr()

    monkeypatch.setattr(setup, "find_pr", find_pr)
    previous = {"target_pr": 123, "head_ref": replacement_head_ref}
    result = setup.publish(
        CASE, tmp_path, "Original title", DIFF, previous, REPOSITORY_ID
    )
    assert result["target_pr"] == 123
    assert result["head_ref"] == replacement_head_ref

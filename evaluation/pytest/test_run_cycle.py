from pathlib import Path
from typing import Any

import evaluate
import pytest
import run_cycle
from common import EvaluationError
from evaluate import same_account_complete

MAPPED = {"target_pr": 2}
CHANGES = "Serialization fails for some arguments."
FINAL = "I verified the fixes and closed the findings."


def snapshot(
    head: str,
    decision: str | None = None,
    review_id: int = 1,
    *,
    open_threads: list[str] | None = None,
) -> dict[str, Any]:
    review = {
        "id": review_id,
        "body": decision,
        "state": "COMMENTED",
        "commit_id": head,
        "user": {"login": "author"},
        "submitted_at": "2025-01-01T10:00:00Z",
    }
    return {
        "pr": {"user": {"login": "author"}, "head": {"sha": head}},
        "reviews": [review] if decision else [],
        "inline": [],
        "open_thread_ids": open_threads or [],
    }


def test_run_cycle_verifies_each_handoff_and_reviewer_final_comment(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    states = iter(
        [
            snapshot("initial"),
            snapshot("initial", CHANGES, open_threads=["root-13"]),
            snapshot("corrected"),
            snapshot("corrected", FINAL, review_id=2),
        ]
    )
    prompts = []
    monkeypatch.setattr(run_cycle, "target_snapshot", lambda *_args: next(states))
    monkeypatch.setattr(
        run_cycle, "launch", lambda _, __, prompt: prompts.append(prompt)
    )
    assert run_cycle.cycle(MAPPED, "author", tmp_path, ["mock-air"], 3)
    assert ["$review-pr" in prompt for prompt in prompts] == [True, False, True]
    assert "$address-review" in prompts[1] and "/pull/2" in prompts[1]
    assert all("publication confirmation" in prompt for prompt in prompts)


def test_no_publication_pauses_after_one_launch(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    states = iter([snapshot("initial"), snapshot("initial")])
    monkeypatch.setattr(run_cycle, "target_snapshot", lambda *_args: next(states))
    monkeypatch.setattr(run_cycle, "launch", lambda *_args: None)
    assert not run_cycle.cycle(MAPPED, "author", tmp_path, ["mock-air"], 8)


def test_runner_resumes_from_a_published_author_reply_on_same_head(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    addressed = snapshot("initial", CHANGES, open_threads=["root-13"])
    addressed["inline"] = [
        {"id": 13, "node_id": "root-13", "pull_request_review_id": 1},
        {
            "id": 14,
            "pull_request_review_id": 2,
            "in_reply_to_id": 13,
            "created_at": "2025-01-01T11:00:00Z",
        },
    ]
    states = iter([addressed, snapshot("initial", FINAL, review_id=3)])
    prompts = []
    monkeypatch.setattr(run_cycle, "target_snapshot", lambda *_args: next(states))
    monkeypatch.setattr(
        run_cycle, "launch", lambda _, __, prompt: prompts.append(prompt)
    )
    assert run_cycle.cycle(MAPPED, "author", tmp_path, ["mock-air"], 1)
    assert len(prompts) == 1 and "$review-pr" in prompts[0]


def test_completion_requires_current_review_from_author_and_no_open_threads() -> None:
    ready = snapshot("current", FINAL)
    assert same_account_complete(ready, "AUTHOR")
    assert not same_account_complete(ready, "different")
    stale = {**ready, "pr": {**ready["pr"], "head": {"sha": "new"}}}
    assert not same_account_complete(stale, "author")
    assert not same_account_complete(snapshot("current"), "author")
    assert not same_account_complete(
        snapshot("current", FINAL, open_threads=["root-13"]), "author"
    )
    placeholder = {**ready["reviews"][0], "id": 2, "body": ""}
    ready["reviews"].append(placeholder)
    assert same_account_complete(ready, "author")
    ready["reviews"].append({**placeholder, "id": 3, "state": "DISMISSED"})
    assert not same_account_complete(ready, "author")


def test_thread_collection_checks_every_page_and_head(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def page(
        identifier: str, *, resolved: bool, head: str = "current"
    ) -> dict[str, Any]:
        return {
            "data": {
                "repository": {
                    "pullRequest": {
                        "headRefOid": head,
                        "reviewThreads": {
                            "nodes": [
                                {
                                    "isResolved": resolved,
                                    "comments": {"nodes": [{"id": identifier}]},
                                }
                            ]
                        },
                    }
                }
            }
        }

    first = page("old", resolved=True)
    monkeypatch.setattr(
        evaluate, "paginated_json", lambda *_args: [first, page("open", resolved=False)]
    )
    assert evaluate.open_thread_ids(2, "current") == ["open"]
    monkeypatch.setattr(
        evaluate,
        "paginated_json",
        lambda *_args: [first, page("open", resolved=False, head="new")],
    )
    with pytest.raises(EvaluationError, match="head changed"):
        evaluate.open_thread_ids(2, "current")


def test_runner_rejects_checkout_containing_evaluation(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(
        run_cycle, "HERE", tmp_path / "project-checkout" / "evaluation" / "pytest"
    )
    monkeypatch.setattr(
        run_cycle, "run", lambda *_args, **_kwargs: str(tmp_path / "project-checkout")
    )
    with pytest.raises(EvaluationError, match="separate target clone"):
        run_cycle.isolated_checkout(tmp_path)

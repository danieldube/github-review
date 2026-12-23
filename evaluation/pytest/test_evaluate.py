import json
import sys
from pathlib import Path
from typing import Any

import evaluate
import pytest
from common import EvaluationError, diff_fingerprint, run, write_json

EXPECTED = [
    {"id": "round-trip", "text": "Preserve report equality on a JSON round trip."}
]


def review(
    id_: int, state: str, commit: str, login: str = "reviewer"
) -> dict[str, Any]:
    return {
        "id": id_,
        "state": state,
        "commit_id": commit,
        "user": {"login": login},
        "submitted_at": f"2025-01-01T10:00:{id_:02}Z",
        "body": "Summary",
    }


def test_approval_and_initial_review_have_independent_revision_checks() -> None:
    initial = review(1, "CHANGES_REQUESTED", "initial")
    other = review(2, "APPROVED", "fix", "human")
    later = review(3, "APPROVED", "fix")
    note = review(4, "COMMENTED", "fix")
    assert evaluate.review_state([other, initial], "reviewer", "initial", "fix") == (
        initial,
        False,
    )
    assert evaluate.review_state(
        [note, later, initial], "Reviewer", "initial", "fix"
    ) == (initial, True)
    assert evaluate.review_state([later, initial], "reviewer", "initial", "newer") == (
        initial,
        False,
    )
    objection = review(5, "CHANGES_REQUESTED", "fix")
    assert evaluate.review_state(
        [initial, later, objection], "reviewer", "initial", "fix"
    ) == (initial, False)


def test_resolved_initial_findings_included_later_and_unanchored_ones_excluded() -> (
    None
):
    initial = review(1, "COMMENTED", "initial")
    inline = {
        "id": 1,
        "pull_request_review_id": 1,
        "original_commit_id": "initial",
        "path": "src/file.py",
        "diff_hunk": "@@ ...",
        "body": "Issue",
        "html_url": "url",
        "resolved": True,
    }
    snapshot = {
        "inline": [inline, {**inline, "id": 2, "pull_request_review_id": 2}],
        "conversation": [{"id": 3, "body": "Revision unknown"}],
    }
    assert set(evaluate.sources(snapshot, initial)) == {"review:1", "inline:1"}


def verdict() -> dict[str, Any]:
    return {
        "expected": [
            {
                "id": "round-trip",
                "detected": True,
                "category": "defect",
                "reason": "Same invariant.",
                "evidence": ["inline:1"],
            }
        ],
        "additional": [
            {
                "finding": status,
                "verdict": status,
                "category": "style",
                "reason": "Reason",
                "evidence": ["inline:1"],
            }
            for status in ("valid", "false_positive", "uncertain")
        ],
        "decision": {"verdict": "justified", "reason": "Confirmed blocker."},
        "strengths": ["Identified the invariant."],
        "weaknesses": ["Raised an unsupported style claim."],
    }


def test_validation_and_report_exclude_uncertain_from_precision() -> None:
    score = evaluate.validate(verdict(), EXPECTED, {"inline:1": "Text"})
    assert evaluate.counts(score) == (1, 1, 1, 1, 1)
    output = evaluate.report(
        [
            {
                "case": {"pr": 1, "expected": EXPECTED},
                "result": score,
                "initial": "CHANGES_REQUESTED",
            },
            {"case": {"pr": 2}, "status": "Pending approval on the current head."},
        ],
        "reviewer",
    )
    for entry in (
        "1/1 (100.0%)",
        "2/3 (66.7%)",
        "1/3 (33.3%)",
        "Pending approval",
        "Confirmed blocker",
    ):
        assert entry in output


def test_judge_must_reference_actual_initial_evidence() -> None:
    with pytest.raises(EvaluationError, match="unknown review evidence"):
        evaluate.validate(verdict(), EXPECTED, {"inline:99": "Later review"})


def test_pending_workflow_does_not_invoke_judge(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    write_json(
        tmp_path / "mapping.json",
        {
            "100": {
                "repository_id": 456,
                "status": "ready",
                "target_pr": 1,
                "url": "url",
                "head": "initial",
            }
        },
    )
    monkeypatch.setattr(evaluate, "RESULTS", tmp_path)
    monkeypatch.setattr(evaluate, "HERE", tmp_path)
    monkeypatch.setattr(evaluate, "load_cases", lambda: [{"pr": 100}])
    monkeypatch.setattr(evaluate, "private_target", lambda: 456)
    monkeypatch.setattr(
        evaluate,
        "collect",
        lambda *args: {
            "reviews": [],
            "inline": [],
            "conversation": [],
            "pr": {"head": {"sha": "initial"}},
        },
    )
    monkeypatch.setattr(
        evaluate, "score", lambda *args: pytest.fail("judge invoked before approval")
    )
    monkeypatch.setattr(sys, "argv", ["evaluate.py", "--reviewer", "reviewer"])
    assert evaluate.main() == 0
    assert "Pending approval" in (tmp_path / "report.md").read_text()


def test_score_passes_verified_diff_and_initial_evidence_to_independent_command(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    initial = review(1, "CHANGES_REQUESTED", "initial")
    diff = "diff --git a/file b/file\n-old\n+new\n"
    mapped = {"base": "base", "head": "initial", "diff_sha256": diff_fingerprint(diff)}
    case = {"expected": EXPECTED, "description": "Original description"}
    snapshot = {
        "pr": {"title": "Original title"},
        "inline": [
            {
                "id": 1,
                "pull_request_review_id": 1,
                "original_commit_id": "initial",
                "path": "file",
                "diff_hunk": diff,
                "body": "Equality is lost",
                "html_url": "url",
            }
        ],
    }
    monkeypatch.setattr(evaluate, "initial_checks", lambda *args: {})
    real_run = run

    def fake_github(*command: str, **kwargs: Any) -> str:
        if command[0] == "gh":
            assert command[-1].endswith("/compare/base...initial")
            return diff
        return real_run(*command, **kwargs)

    monkeypatch.setattr(evaluate, "run", fake_github)
    judge = [
        sys.executable,
        "-c",
        "import sys; prompt = sys.stdin.read(); assert 'Equality is lost' in prompt; "
        "assert 'CHANGES_REQUESTED' in prompt; print(sys.argv[1])",
        json.dumps(verdict()),
    ]
    assert evaluate.score(case, mapped, snapshot, initial, judge, tmp_path) == verdict()
    assert (tmp_path / "judge-response.txt").exists()


def test_evaluate_requires_mapping_for_current_repository(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    write_json(
        tmp_path / "mapping.json",
        {"100": {"repository_id": 321, "status": "ready", "target_pr": 1}},
    )
    monkeypatch.setattr(evaluate, "RESULTS", tmp_path)
    monkeypatch.setattr(evaluate, "private_target", lambda: 456)
    monkeypatch.setattr(sys, "argv", ["evaluate.py", "--reviewer", "reviewer"])
    with pytest.raises(EvaluationError, match=r"Rerun setup.py"):
        evaluate.main()

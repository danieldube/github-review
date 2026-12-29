from pathlib import Path

import pytest

from professional_pr_review.bundle import (
    SKILL_REFERENCES,
    Bundle,
    ReviewSkillError,
    load_bundle,
    validate_files,
)
from professional_pr_review.deployment import Installation, _locked


@pytest.fixture
def bundles() -> dict[str, Bundle]:
    return {name: load_bundle(name) for name in SKILL_REFERENCES}


@pytest.fixture
def newer(bundles: dict[str, Bundle]) -> dict[str, Bundle]:
    result = {}
    for name, bundle in bundles.items():
        files = bundle.files.copy()
        version = f"{bundle.version.split('.')[0]}.999.0"
        files["SKILL.md"] = files["SKILL.md"].replace(
            f'version: "{bundle.version}"'.encode(), f'version: "{version}"'.encode()
        )
        result[name] = validate_files(files, name)
    return result


def test_lifecycle_and_repeated_actions(
    tmp_path: Path, bundles: dict[str, Bundle], newer: dict[str, Bundle]
) -> None:
    installation = Installation(tmp_path)
    assert installation.status(bundles).count("Skill absent") == len(bundles)
    assert not installation.agents.exists()
    installation.mutate("install", bundles)
    other_skill = installation.skills / "other-skill"
    other_skill.mkdir()
    other_file = other_skill / "SKILL.md"
    other_file.write_text("unrelated", encoding="utf-8")
    config = installation.agents / "config"
    config.write_text("preserve", encoding="utf-8")

    canonical = [installation.skills / name / "SKILL.md" for name in bundles]
    first_mtimes = [path.stat().st_mtime_ns for path in canonical]
    assert "already current" in installation.mutate("install", bundles)
    assert [path.stat().st_mtime_ns for path in canonical] == first_mtimes
    assert "Updated" in installation.mutate("install", newer)
    for name, bundle in newer.items():
        for filename, content in bundle.files.items():
            assert (installation.skills / name / filename).read_bytes() == content
    updated_mtimes = [path.stat().st_mtime_ns for path in canonical]
    assert "already current" in installation.mutate("install", newer)
    assert [path.stat().st_mtime_ns for path in canonical] == updated_mtimes
    assert not installation.pending.exists()
    assert "Uninstalled" in installation.mutate("uninstall")
    assert "already absent" in installation.mutate("uninstall")
    assert all(not path.exists() for path in canonical)
    assert other_file.read_text(encoding="utf-8") == "unrelated"
    assert config.read_text(encoding="utf-8") == "preserve"


@pytest.mark.parametrize(
    "kind", ["unmanaged", "modified", "extra", "removed", "empty-directory"]
)
def test_conflict_preserves_skill_destinations(
    tmp_path: Path, bundles: dict[str, Bundle], kind: str
) -> None:
    installation = Installation(tmp_path)
    target = installation.skills / "address-review"
    skill = target / "SKILL.md"
    installation.mutate("install", bundles)
    if kind == "unmanaged":
        (target / ".address-review-install.json").unlink()
    elif kind == "modified":
        skill.write_bytes(skill.read_bytes() + b"\nLocal customization\n")
    elif kind == "extra":
        (target / "notes.txt").write_text("mine", encoding="utf-8")
    elif kind == "removed":
        skill.unlink()
    elif kind == "empty-directory":
        (target / "user-directory").mkdir()
    before = _snapshot(installation.skills)
    for action in ("install", "uninstall"):
        with pytest.raises(ReviewSkillError, match="Conflicting installation"):
            installation.mutate(action, bundles)
    assert _snapshot(installation.skills) == before
    assert "Conflicting installation" in installation.status(bundles)


def _snapshot(directory: Path) -> dict[Path, bytes | None]:
    return {
        path: path.read_bytes() if path.is_file() else None
        for path in directory.rglob("*")
    }


def test_symlinked_destination_is_preserved(
    tmp_path: Path, bundles: dict[str, Bundle]
) -> None:
    installation = Installation(tmp_path)
    installation.skills.mkdir(parents=True)
    target = installation.skills / "address-review"
    outside = tmp_path / "outside"
    outside.mkdir()
    try:
        target.symlink_to(outside, target_is_directory=True)
    except OSError:
        pytest.skip("Directory symlinks are unavailable")
    with pytest.raises(ReviewSkillError, match="Conflicting installation"):
        installation.mutate("install", bundles)
    assert target.is_symlink()
    assert not (installation.skills / "review-pr").exists()
    assert list(outside.iterdir()) == []


@pytest.mark.parametrize(
    ("action", "existing"), [("install", False), ("install", True), ("uninstall", True)]
)
def test_failed_final_change_rolls_back_all_skills(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    bundles: dict[str, Bundle],
    newer: dict[str, Bundle],
    action: str,
    existing: bool,
) -> None:
    installation = Installation(tmp_path)
    if existing:
        installation.mutate("install", bundles)
    before = _snapshot(installation.skills)
    rename = Path.rename

    def fail_final_change(path: Path, target: Path) -> Path:
        failing_directory = "backup" if action == "uninstall" else "new"
        if (
            path.name == "implement-increment"
            and target.parent.name == failing_directory
        ):
            raise OSError("transaction interrupted")
        if path.name == "implement-increment" and path.parent.name == failing_directory:
            raise OSError("transaction interrupted")
        return rename(path, target)

    with monkeypatch.context() as context:
        context.setattr(Path, "rename", fail_final_change)
        with pytest.raises(OSError, match="transaction interrupted"):
            installation.mutate(action, newer)
    assert _snapshot(installation.skills) == before
    assert not installation.pending.exists()


def test_interrupted_transaction_recovers_on_next_command(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    bundles: dict[str, Bundle],
    newer: dict[str, Bundle],
) -> None:
    installation = Installation(tmp_path)
    installation.mutate("install", bundles)
    before = _snapshot(installation.skills)
    rename = Path.rename

    def interrupt(path: Path, target: Path) -> Path:
        if path == installation.pending / "new" / "address-review":
            raise KeyboardInterrupt
        return rename(path, target)

    def prevent_recovery(self: Installation) -> None:
        raise KeyboardInterrupt

    with monkeypatch.context() as context:
        context.setattr(Path, "rename", interrupt)
        context.setattr(Installation, "_rollback", prevent_recovery)
        with pytest.raises(KeyboardInterrupt):
            installation.mutate("install", newer)
    assert "Interrupted deployment" in installation.status(bundles)
    assert installation.pending.exists()
    installation.mutate("install", bundles)
    assert _snapshot(installation.skills) == before
    assert not installation.pending.exists()


def test_refuses_concurrent_mutation(
    tmp_path: Path, bundles: dict[str, Bundle]
) -> None:
    installation = Installation(tmp_path)
    installation.mutate("install", bundles)
    with (
        _locked(installation.agents / ".review-pr.lock"),
        pytest.raises(ReviewSkillError, match="Could not lock deployment"),
    ):
        installation.mutate("uninstall")
    assert installation.status(bundles).count("(current)") == len(bundles)


def test_preserves_destination_created_during_staging(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, bundles: dict[str, Bundle]
) -> None:
    installation = Installation(tmp_path)
    target = installation.skills / "address-review"
    write_bytes = Path.write_bytes

    def create_conflict(path: Path, data: bytes) -> int:
        if path.name == "SKILL.md" and path.parent.name == "address-review":
            target.mkdir()
        return write_bytes(path, data)

    monkeypatch.setattr(Path, "write_bytes", create_conflict)
    with pytest.raises(ReviewSkillError, match="Conflicting installation"):
        installation.mutate("install", bundles)
    assert target.is_dir()
    assert not list(target.iterdir())
    assert not (installation.skills / "review-pr").exists()


@pytest.mark.parametrize("existing", [False, True])
def test_preserves_destination_created_after_first_publish(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    bundles: dict[str, Bundle],
    newer: dict[str, Bundle],
    existing: bool,
) -> None:
    installation = Installation(tmp_path)
    review = installation.skills / "review-pr"
    conflict = installation.skills / "address-review"
    if existing:
        installation.mutate("install", bundles)
        conflict.rename(tmp_path / "previous-address-review")
    before = _snapshot(review)
    rename = Path.rename

    def publish_then_create_conflict(path: Path, target: Path) -> Path:
        result = rename(path, target)
        if path == installation.pending / "new" / "review-pr":
            assert target == review
            conflict.mkdir()
            (conflict / "SKILL.md").write_text("manual", encoding="utf-8")
        return result

    with monkeypatch.context() as context:
        context.setattr(Path, "rename", publish_then_create_conflict)
        with pytest.raises(ReviewSkillError, match="Conflicting installation"):
            installation.mutate("install", newer)

    assert review.exists() == existing
    assert _snapshot(review) == before
    assert (conflict / "SKILL.md").read_text(encoding="utf-8") == "manual"
    assert not installation.pending.exists()
    conflict.rename(tmp_path / "manual-installation")
    installation.mutate("install", newer)
    assert installation.status(newer).count("(current)") == len(newer)

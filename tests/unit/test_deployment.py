from pathlib import Path

import pytest

from professional_pr_review.bundle import (
    Bundle,
    ReviewSkillError,
    load_bundle,
    validate_files,
)
from professional_pr_review.deployment import Installation, _locked


@pytest.fixture
def newer() -> Bundle:
    current = load_bundle()
    files = current.files.copy()
    version = f"{current.version.split('.')[0]}.999.0"
    files["SKILL.md"] = files["SKILL.md"].replace(
        f'version: "{current.version}"'.encode(), f'version: "{version}"'.encode()
    )
    return validate_files(files)


def test_lifecycle_and_repeated_actions(tmp_path: Path, newer: Bundle) -> None:
    installation = Installation(tmp_path)
    bundle = load_bundle()
    assert "Skill absent" in installation.status(bundle)
    assert not installation.agents.exists()
    with pytest.raises(ReviewSkillError, match="Run install"):
        installation.mutate("update", bundle)
    installation.mutate("install", bundle)
    other_skill = installation.skills / "other-skill"
    other_skill.mkdir()
    other_file = other_skill / "SKILL.md"
    other_file.write_text("unrelated", encoding="utf-8")
    config = installation.agents / "config"
    config.write_text("preserve", encoding="utf-8")

    canonical = installation.target / "SKILL.md"
    first_mtime = canonical.stat().st_mtime_ns
    assert "already current" in installation.mutate("install", bundle)
    assert canonical.stat().st_mtime_ns == first_mtime
    assert f"Installed {bundle.version}" in installation.status(newer)
    assert f"Available {newer.version}" in installation.status(newer)
    with pytest.raises(ReviewSkillError, match="Run update"):
        installation.mutate("install", newer)
    installation.mutate("update", newer)
    for name, content in newer.files.items():
        assert (installation.target / name).read_bytes() == content
    updated_mtime = canonical.stat().st_mtime_ns
    assert "already current" in installation.mutate("update", newer)
    assert canonical.stat().st_mtime_ns == updated_mtime
    assert not installation.backup.exists()
    assert "Uninstalled" in installation.mutate("uninstall")
    assert "already absent" in installation.mutate("uninstall")
    assert not installation.target.exists()
    assert other_file.read_text(encoding="utf-8") == "unrelated"
    assert config.read_text(encoding="utf-8") == "preserve"


@pytest.mark.parametrize(
    "kind", ["unmanaged", "modified", "extra", "removed", "empty-directory"]
)
def test_conflict_is_preserved(tmp_path: Path, kind: str) -> None:
    installation = Installation(tmp_path)
    bundle = load_bundle()
    skill = installation.target / "SKILL.md"
    if kind == "unmanaged":
        installation.target.mkdir(parents=True)
        skill.write_bytes(bundle.files["SKILL.md"])
    else:
        installation.mutate("install", bundle)
        if kind == "modified":
            skill.write_bytes(skill.read_bytes() + b"\nLocal customization\n")
        elif kind == "extra":
            (installation.target / "notes.txt").write_text("mine", encoding="utf-8")
        elif kind == "removed":
            skill.unlink()
        else:
            (installation.target / "user-directory").mkdir()
    before = {
        p: p.read_bytes() if p.is_file() else None
        for p in installation.target.rglob("*")
    }
    for action in ("install", "update", "uninstall"):
        with pytest.raises(ReviewSkillError, match="Conflicting installation"):
            installation.mutate(action, bundle)
    after = {
        p: p.read_bytes() if p.is_file() else None
        for p in installation.target.rglob("*")
    }
    assert before == after
    assert "Conflicting installation" in installation.status(bundle)


def test_symlinked_destination_is_preserved(tmp_path: Path) -> None:
    installation = Installation(tmp_path)
    installation.skills.mkdir(parents=True)
    outside = tmp_path / "outside"
    outside.mkdir()
    try:
        installation.target.symlink_to(outside, target_is_directory=True)
    except OSError:
        pytest.skip("Directory symlinks are unavailable")
    with pytest.raises(ReviewSkillError, match="Conflicting installation"):
        installation.mutate("install", load_bundle())
    assert installation.target.is_symlink()
    assert list(outside.iterdir()) == []


@pytest.mark.parametrize("action", ["install", "update"])
def test_failed_promotion_preserves_previous_state(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, newer: Bundle, action: str
) -> None:
    installation = Installation(tmp_path)
    current = load_bundle()
    if action == "update":
        installation.mutate("install", current)
    rename = Path.rename

    def fail_stage(path: Path, target: Path) -> Path:
        if path.parent.name.startswith(".review-pr-stage-"):
            raise OSError("promotion interrupted")
        return rename(path, target)

    monkeypatch.setattr(Path, "rename", fail_stage)
    with pytest.raises(OSError, match="promotion interrupted"):
        installation.mutate(action, newer)
    if action == "update":
        assert f"Installed {current.version}" in installation.status(newer)
    else:
        assert not installation.target.exists()
    assert not installation.backup.exists()
    assert not list(installation.agents.glob(".review-pr-stage-*"))


@pytest.mark.parametrize("blank_target", [True, False])
def test_interrupted_update_recovers(
    tmp_path: Path, newer: Bundle, blank_target: bool
) -> None:
    installation = Installation(tmp_path)
    old = load_bundle()
    installation.mutate("install", old)
    installation.target.rename(installation.backup)
    if not blank_target:
        elsewhere = tmp_path / "staging"
        elsewhere.mkdir()
        staging = Installation(elsewhere)
        staging.mutate("install", newer)
        staging.target.rename(installation.target)
    assert "Interrupted update" in installation.status(newer)
    installation.mutate("update", newer)
    assert f"Installed {newer.version} (current)" in installation.status(newer)
    assert not installation.backup.exists()


def test_refuses_concurrent_mutation(tmp_path: Path) -> None:
    installation = Installation(tmp_path)
    bundle = load_bundle()
    installation.mutate("install", bundle)
    with (
        _locked(installation.agents / ".review-pr.lock"),
        pytest.raises(ReviewSkillError, match="Could not lock deployment"),
    ):
        installation.mutate("uninstall")
    assert installation.target.is_dir()


def test_preserves_destination_created_during_staging(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    installation = Installation(tmp_path)
    write_bytes = Path.write_bytes

    def create_conflict(path: Path, data: bytes) -> int:
        if path.name == "SKILL.md":
            installation.target.mkdir()
        return write_bytes(path, data)

    monkeypatch.setattr(Path, "write_bytes", create_conflict)
    with pytest.raises(ReviewSkillError, match="Conflicting installation"):
        installation.mutate("install", load_bundle())
    assert installation.target.is_dir()
    assert not list(installation.target.iterdir())

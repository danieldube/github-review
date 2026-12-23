import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from professional_pr_review import cli
from professional_pr_review.bundle import ReviewSkillError, load_bundle, validate_files
from professional_pr_review.cli import main


@pytest.mark.parametrize("interrupted", [False, True])
def test_managed_review_installation_upgrades_to_both_skills(
    tmp_path: Path, interrupted: bool
) -> None:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    scope = ["--scope", "repo", "--repo", str(tmp_path)]
    skills = tmp_path / ".agents" / "skills"
    original = skills / "review-pr"
    bundle = load_bundle()
    legacy_files = bundle.files.copy()
    legacy_files["SKILL.md"] = legacy_files["SKILL.md"].replace(
        f'version: "{bundle.version}"'.encode(), b'version: "0.1.0"'
    )
    legacy = validate_files(legacy_files)
    for name, content in legacy.files.items():
        path = original / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    (original / ".review-pr-install.json").write_text(
        json.dumps(
            {
                "schema": 1,
                "name": legacy.name,
                "version": legacy.version,
                "files": legacy.checksums,
            }
        ),
        encoding="utf-8",
    )

    if interrupted:
        original.rename(skills.parent / ".review-pr.previous")
    assert main(["install", *scope]) == 0
    assert (skills / "address-review" / "SKILL.md").is_file()
    assert (original / "SKILL.md").read_bytes() == bundle.files["SKILL.md"]
    assert main(["uninstall", *scope]) == 0
    assert not original.exists()
    assert not (skills / "address-review").exists()


def test_personal_install_uses_isolated_home(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    assert main(["validate"]) == 0
    assert main(["install"]) == 0
    target = tmp_path / ".agents" / "skills" / "review-pr"
    bundle = load_bundle()
    assert {
        p.relative_to(target).as_posix() for p in target.rglob("*") if p.is_file()
    } == {
        *bundle.files,
        ".review-pr-install.json",
    }
    for name, data in bundle.files.items():
        assert (target / name).read_bytes() == data
    assert main(["status"]) == 0
    assert f"Installed {bundle.version} (current)" in capsys.readouterr().out
    assert main(["uninstall"]) == 0
    assert not target.exists()


def test_repo_scope_discovers_root(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    subdir = tmp_path / "nested"
    subdir.mkdir()
    monkeypatch.chdir(subdir)
    assert main(["install", "--scope", "repo"]) == 0
    target = tmp_path / ".agents" / "skills" / "review-pr" / "SKILL.md"
    assert target.is_file()
    assert not (subdir / ".agents").exists()
    assert main(["install", "--scope", "repo", "--repo", str(tmp_path)]) == 0
    assert main(["uninstall", "--scope", "repo"]) == 0
    assert not target.exists()


def test_uninstall_does_not_load_bundles(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    scope = ["--scope", "repo", "--repo", str(tmp_path)]
    assert main(["install", *scope]) == 0

    def unavailable_bundle(name: str) -> None:
        raise ReviewSkillError(f"Bundle unavailable: {name}")

    monkeypatch.setattr(cli, "load_bundle", unavailable_bundle)
    assert main(["uninstall", *scope]) == 0
    assert not (tmp_path / ".agents" / "skills" / "review-pr").exists()
    assert not (tmp_path / ".agents" / "skills" / "address-review").exists()


def test_non_repo_returns_error(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["install", "--scope", "repo", "--repo", str(tmp_path)]) == 1
    assert "No Git working tree" in capsys.readouterr().err
    assert not (tmp_path / ".agents").exists()


@pytest.mark.skipif(os.name == "nt", reason="Windows disallows line breaks in paths")
@pytest.mark.parametrize("suffix", ["\n", "\r", "\r\n"])
def test_install_preserves_repository_path_suffix(tmp_path: Path, suffix: str) -> None:
    sibling = tmp_path / "checkout"
    requested = tmp_path / f"checkout{suffix}"
    for repository in (sibling, requested):
        subprocess.run(["git", "init", "-q", str(repository)], check=True)

    assert main(["install", "--scope", "repo", "--repo", str(requested)]) == 0
    assert (requested / ".agents" / "skills" / "review-pr" / "SKILL.md").is_file()
    assert not (sibling / ".agents").exists()


def test_repo_scope_supports_unicode_path(tmp_path: Path) -> None:
    requested = tmp_path / "café"
    subprocess.run(["git", "init", "-q", str(requested)], check=True)
    source = Path(__file__).resolve().parents[2] / "src"
    env = {
        **os.environ,
        "LC_ALL": "C",
        "PYTHONCOERCECLOCALE": "0",
        "PYTHONIOENCODING": "utf-8:surrogateescape",
        "PYTHONUTF8": "0",
        "PYTHONPATH": str(source),
    }

    result = subprocess.run(
        [sys.executable, "-m", "professional_pr_review", "install", "--scope", "repo"],
        cwd=requested,
        env=env,
        capture_output=True,
    )
    assert result.returncode == 0, result.stderr
    assert (requested / ".agents" / "skills" / "review-pr" / "SKILL.md").is_file()

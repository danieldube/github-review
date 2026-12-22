import os
import subprocess
import sys
from pathlib import Path

import pytest

from professional_pr_review.bundle import load_bundle
from professional_pr_review.cli import main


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
    assert main(["update", "--scope", "repo", "--repo", str(tmp_path)]) == 0
    assert main(["uninstall", "--scope", "repo"]) == 0
    assert not target.exists()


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

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from github_workflow_skills import cli, deployment
from github_workflow_skills.bundle import (
    Bundle,
    SkillError,
    load_bundle,
    validate_files,
)
from github_workflow_skills.cli import main


@pytest.mark.parametrize("interrupted", [False, True])
def test_managed_review_installation_upgrades_to_all_bundled_skills(
    tmp_path: Path, interrupted: bool
) -> None:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    scope = ["--scope", "repo", "--repo", str(tmp_path)]
    skills = tmp_path / ".agents" / "skills"
    original = skills / "review-pr"
    bundle = load_bundle("review-pr")
    legacy_files = bundle.files.copy()
    legacy_files["SKILL.md"] = legacy_files["SKILL.md"].replace(
        f'version: "{bundle.version}"'.encode(), b'version: "0.1.0"'
    )
    legacy = validate_files(legacy_files, "review-pr")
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
    assert (skills / "implement-increment" / "SKILL.md").is_file()
    assert (original / "SKILL.md").read_bytes() == bundle.files["SKILL.md"]
    assert main(["uninstall", *scope]) == 0
    assert not original.exists()
    assert list(skills.iterdir()) == []


def test_two_skill_installation_upgrades_to_include_implement_increment(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    scope = ["--scope", "repo", "--repo", str(tmp_path)]
    skills = tmp_path / ".agents" / "skills"
    previous = {
        name: cli.SKILL_REFERENCES[name] for name in ("review-pr", "address-review")
    }

    def load_previous_bundle(name: str) -> Bundle:
        bundle = load_bundle(name)
        files = bundle.files.copy()
        files["SKILL.md"] = files["SKILL.md"].replace(
            f'version: "{bundle.version}"'.encode(), b'version: "0.2.4"'
        )
        return validate_files(files, name)

    with monkeypatch.context() as context:
        context.setattr(cli, "SKILL_REFERENCES", previous)
        context.setattr(deployment, "SKILL_REFERENCES", previous)
        context.setattr(cli, "load_bundle", load_previous_bundle)
        assert main(["install", *scope]) == 0

    assert main(["status", *scope]) == 0
    assert "Incomplete installation." in capsys.readouterr().out
    assert main(["install", *scope]) == 0
    bundle = load_bundle("implement-increment")
    target = skills / bundle.name
    for filename, content in bundle.files.items():
        assert (target / filename).read_bytes() == content
    assert main(["status", *scope]) == 0
    status = capsys.readouterr().out
    assert f"{bundle.name}: Available {bundle.version}" in status
    assert status.count("(current)") == 3
    for name in previous:
        for filename, content in load_bundle(name).files.items():
            assert (skills / name / filename).read_bytes() == content
    assert main(["uninstall", *scope]) == 0
    assert list(skills.iterdir()) == []


@pytest.fixture
def previous_address_review(tmp_path: Path) -> Path:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    name = "address-review"
    target = tmp_path / ".agents" / "skills" / name
    previous = Bundle(
        "0.2.4",
        {
            "SKILL.md": (
                b"---\nname: address-review\ndescription: Address review feedback\n"
                b'license: MIT\nmetadata:\n  version: "0.2.4"\n---\n'
                b"Read the [workflow](references/workflow.md) and "
                b"[GitHub operations](references/github-operations.md).\n"
            ),
            "references/workflow.md": b"Evaluate and fix review findings.\n",
            "references/github-operations.md": b"Verify the head before publishing.\n",
        },
        name,
    )
    for filename, content in previous.files.items():
        path = target / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    (target / f".{name}-install.json").write_text(
        json.dumps(
            {
                "schema": 1,
                "name": name,
                "version": previous.version,
                "files": previous.checksums,
            }
        ),
        encoding="utf-8",
    )
    return target


@pytest.mark.parametrize("action", ["install", "uninstall"])
def test_accepts_previous_managed_address_review(
    previous_address_review: Path,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    action: str,
) -> None:
    scope = ["--scope", "repo", "--repo", str(tmp_path)]
    assert main(["status", *scope]) == 0
    assert "Installed 0.2.4 (differs from available package)" in capsys.readouterr().out
    assert main([action, *scope]) == 0
    if action == "install":
        bundle = load_bundle("address-review")
        for filename, content in bundle.files.items():
            assert (previous_address_review / filename).read_bytes() == content
    else:
        assert not previous_address_review.exists()


def test_rejects_modified_previous_address_review(
    previous_address_review: Path,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    workflow = previous_address_review / "references" / "workflow.md"
    workflow.write_bytes(b"Local customization.\n")
    scope = ["--scope", "repo", "--repo", str(tmp_path)]
    assert main(["install", *scope]) == 1
    assert "Conflicting installation" in capsys.readouterr().err
    assert workflow.read_bytes() == b"Local customization.\n"


def test_personal_install_uses_isolated_home(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    assert main(["validate"]) == 0
    assert main(["install"]) == 0
    target = tmp_path / ".agents" / "skills" / "review-pr"
    bundle = load_bundle("review-pr")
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
        raise SkillError(f"Bundle unavailable: {name}")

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
        [sys.executable, "-m", "github_workflow_skills", "install", "--scope", "repo"],
        cwd=requested,
        env=env,
        capture_output=True,
    )
    assert result.returncode == 0, result.stderr
    assert (requested / ".agents" / "skills" / "review-pr" / "SKILL.md").is_file()


def test_installer_uses_project_command_name(
    capsys: pytest.CaptureFixture[str],
) -> None:
    with pytest.raises(SystemExit) as exit_info:
        main(["--help"])
    assert exit_info.value.code == 0
    assert capsys.readouterr().out.startswith("usage: github-workflow-skills ")

    assert (
        main(["status", "--scope", "repo", "--repo", str(Path.cwd() / "missing")]) == 1
    )
    assert capsys.readouterr().err.startswith("github-workflow-skills: ")

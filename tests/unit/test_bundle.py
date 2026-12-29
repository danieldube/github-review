from pathlib import Path

import pytest

from professional_pr_review.bundle import ReviewSkillError, load_bundle, validate_files


@pytest.mark.parametrize(
    "skill", ["review-pr", "address-review", "implement-increment"]
)
def test_bundle_matches_project_version(skill: str) -> None:
    import tomllib

    project_file = Path(__file__).resolve().parents[2] / "pyproject.toml"
    project = tomllib.loads(project_file.read_text(encoding="utf-8"))
    assert load_bundle(skill).version == project["project"]["version"]


@pytest.mark.parametrize(
    ("before", "after", "error"),
    [
        (b"name: review-pr", b"name: other", "frontmatter"),
        (b'version: "0.', b'version: "bad.', "frontmatter"),
        (b"description: Conduct", b"description: null # Conduct", "plain YAML"),
        (
            b"references/workflow.md",
            b"references/nonexistent.md",
            "Broken local reference",
        ),
        (b"](references/workflow.md)", b"](https://example.com)", "link directly"),
    ],
)
def test_invalid_entrypoint(before: bytes, after: bytes, error: str) -> None:
    files = load_bundle().files.copy()
    assert before in files["SKILL.md"]
    files["SKILL.md"] = files["SKILL.md"].replace(before, after)
    with pytest.raises(ReviewSkillError, match=error):
        validate_files(files)


def test_missing_resource() -> None:
    files = load_bundle().files.copy()
    del files["references/workflow.md"]
    with pytest.raises(ReviewSkillError, match=r"missing references/workflow.md"):
        validate_files(files)


@pytest.mark.parametrize(
    "description", [b"true", b"FALSE", b"Null ", b"Yes", b"off", b"n"]
)
def test_rejects_plain_description_with_implicit_yaml_type(description: bytes) -> None:
    files = load_bundle().files.copy()
    lines = files["SKILL.md"].splitlines()
    lines[2] = b"description: " + description
    files["SKILL.md"] = b"\n".join(lines)
    with pytest.raises(ReviewSkillError, match="plain YAML description"):
        validate_files(files)


def test_address_review_bundle_requires_communication_guide() -> None:
    files = load_bundle("address-review").files.copy()
    del files["references/communication.md"]
    with pytest.raises(ReviewSkillError, match=r"missing references/communication.md"):
        validate_files(files, "address-review")

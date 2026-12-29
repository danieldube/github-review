"""Load and validate this project's instruction-only Agent Skills."""

import re
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from urllib.parse import unquote, urlsplit

NAME = "review-pr"
VERSION_PATTERN = r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)"
ENTRYPOINT = "SKILL.md"
SKILL_REFERENCES = {
    NAME: {
        "references/workflow.md",
        "references/review-methodology.md",
        "references/communication.md",
        "references/github-operations.md",
    },
    "address-review": {
        "references/workflow.md",
        "references/communication.md",
        "references/github-operations.md",
    },
    "implement-increment": {"references/workflow.md"},
}


class ReviewSkillError(Exception):
    """Report a validation or installation problem to the operator."""


def is_link(path: Path) -> bool:
    return path.is_symlink() or path.is_junction()


def read_tree(root: Path) -> dict[str, bytes]:
    """Read plain files and reject filesystem objects the installer cannot own."""
    if is_link(root) or not root.is_dir():
        raise ReviewSkillError(f"Expected a regular directory at {root}")
    files = {}
    for path in root.iterdir():
        if is_link(path):
            raise ReviewSkillError(f"Unexpected link at {path}")
        if path.is_dir():
            children = read_tree(path)
            if not children:
                raise ReviewSkillError(f"Unexpected empty directory at {path}")
            files.update(
                {f"{path.name}/{name}": data for name, data in children.items()}
            )
        elif path.is_file():
            files[path.name] = path.read_bytes()
        else:
            raise ReviewSkillError(f"Unexpected filesystem object at {path}")
    return files


@dataclass(frozen=True)
class Bundle:
    version: str
    files: dict[str, bytes]
    name: str = NAME

    @property
    def checksums(self) -> dict[str, str]:
        return {name: sha256(data).hexdigest() for name, data in self.files.items()}


def validate_files(
    files: dict[str, bytes], skill: str = NAME, *, allow_previous_layout: bool = False
) -> Bundle:
    references = SKILL_REFERENCES[skill]
    if allow_previous_layout and skill == "address-review":
        previous_references = {
            "references/workflow.md",
            "references/github-operations.md",
        }
        if files.keys() == previous_references | {ENTRYPOINT}:
            references = previous_references
    expected = references | {ENTRYPOINT}
    if files.keys() != expected:
        missing = ", ".join(sorted(expected - files.keys())) or "none"
        extra = ", ".join(sorted(files.keys() - expected)) or "none"
        raise ReviewSkillError(
            f"Unexpected bundle contents (missing {missing}; extra {extra})"
        )

    documents = {name: data.decode("utf-8") for name, data in files.items()}
    lines = documents[ENTRYPOINT].splitlines()
    # This project deliberately uses a small, fixed subset of YAML.
    frontmatter = re.fullmatch(
        rf"name: {re.escape(skill)}\ndescription: ([^\n]+)\nlicense: MIT\nmetadata:\n"
        rf'  version: "({VERSION_PATTERN})"',
        "\n".join(lines[1:6]),
    )
    if (
        len(lines) < 8
        or lines[0] != "---"
        or lines[6] != "---"
        or frontmatter is None
        or not "\n".join(lines[7:]).strip()
    ):
        raise ReviewSkillError("Invalid SKILL.md frontmatter or missing instructions")
    description = frontmatter[1]
    # YAML 1.1 and 1.2 resolve some alphabetic plain scalars to booleans or null.
    implicit_types = {"y", "yes", "n", "no", "true", "false", "on", "off", "null"}
    if (
        not 0 < len(description.strip()) <= 1024
        or not description[0].isalpha()
        or description.strip().lower() in implicit_types
        or ": " in description
        or ":\t" in description
        or description.rstrip().endswith(":")
        or re.search(r"\s#", description)
    ):
        raise ReviewSkillError(
            "Expected a non-empty plain YAML description of at most 1024 characters"
        )

    entry_links = set()
    for name, document in documents.items():
        if not document.strip():
            raise ReviewSkillError(f"Empty document at {name}")
        for link in re.findall(r"\]\(([^\s)]+)\)", document):
            target = urlsplit(link.strip("<>"))
            if target.scheme in {"http", "https"} or not target.path:
                continue
            resolved = (Path(name).parent / unquote(target.path)).as_posix()
            if target.scheme or target.netloc or resolved not in files:
                raise ReviewSkillError(f"Broken local reference {link} in {name}")
            if name == ENTRYPOINT:
                entry_links.add(resolved)
    if not entry_links >= references:
        raise ReviewSkillError(
            "SKILL.md must link directly to every required reference"
        )
    return Bundle(frontmatter[2], files, skill)


def load_bundle(skill: str = NAME) -> Bundle:
    packaged = Path(__file__).parent / "skills"
    source = (
        packaged
        if packaged.exists()
        else Path(__file__).resolve().parents[2] / "skills"
    )
    return validate_files(read_tree(source / skill), skill)

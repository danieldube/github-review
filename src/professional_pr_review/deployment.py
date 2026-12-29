"""Stage, verify and replace managed installations on the local filesystem."""

import json
import os
import stat
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

from .bundle import (
    SKILL_REFERENCES,
    Bundle,
    ReviewSkillError,
    is_link,
    read_tree,
    validate_files,
)


def _exists(path: Path) -> bool:
    return path.exists() or is_link(path)


def _manifest(bundle: Bundle) -> dict[str, object]:
    return {
        "schema": 1,
        "name": bundle.name,
        "version": bundle.version,
        "files": bundle.checksums,
    }


@contextmanager
def _locked(path: Path) -> Iterator[None]:
    # Keep one stable lock inode so a waiting process cannot acquire a stale lock.
    if _exists(path) and (is_link(path) or not path.is_file()):
        raise ReviewSkillError(f"Unexpected lock path at {path}")
    flags = os.O_RDWR | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0)
    with os.fdopen(os.open(path, flags, 0o600), "r+b") as lock:
        if not stat.S_ISREG(os.fstat(lock.fileno()).st_mode):
            raise ReviewSkillError(f"Expected a regular lock file at {path}")
        try:
            if sys.platform == "win32":
                import msvcrt

                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as error:
            raise ReviewSkillError(
                f"Could not lock deployment at {path}: {error}"
            ) from error
        yield


class Installation:
    def __init__(self, base: Path) -> None:
        self.agents = base / ".agents"
        self.skills = self.agents / "skills"
        self.pending = self.agents / ".pr-review.pending"

    def _check_parents(self) -> None:
        for directory in (self.agents, self.skills):
            if _exists(directory) and (is_link(directory) or not directory.is_dir()):
                raise ReviewSkillError(f"Expected a regular directory at {directory}")

    def _installed(self) -> dict[str, Bundle | None]:
        return {name: _managed(self.skills / name, name) for name in SKILL_REFERENCES}

    def status(self, available: dict[str, Bundle]) -> str:
        self._check_parents()
        lines = [str(self.skills)]
        installed_count = 0
        for name, bundle in available.items():
            lines.append(f"{name}: Available {bundle.version}")
            try:
                installed = _managed(self.skills / name, name)
            except ReviewSkillError as error:
                lines.append(str(error))
                continue
            if installed is None:
                lines.append("Skill absent at destination.")
            else:
                installed_count += 1
                comparison = (
                    "current"
                    if installed == bundle
                    else "differs from available package"
                )
                lines.append(f"Installed {installed.version} ({comparison}).")
        if 0 < installed_count < len(available):
            lines.append("Incomplete installation.")
        if _exists(self.pending) or any(
            _exists(self.agents / f".{name}.previous") for name in available
        ):
            lines.append("Interrupted deployment pending recovery.")
        return "\n".join(lines)

    def _discard(self, directory: Path) -> None:
        # Move out of the discovery and recovery paths before deleting files.
        with TemporaryDirectory(
            prefix=".pr-review-cleanup-", dir=self.agents
        ) as temporary:
            directory.rename(Path(temporary) / directory.name)

    def _recover_legacy(self) -> None:
        for name in SKILL_REFERENCES:
            previous = self.agents / f".{name}.previous"
            if _managed(previous, name) is None:
                continue
            target = self.skills / name
            if _managed(target, name) is None:
                previous.rename(target)
            else:
                self._discard(previous)

    def mutate(self, action: str, available: dict[str, Bundle] | None = None) -> str:
        if action != "uninstall" and (
            available is None or available.keys() != SKILL_REFERENCES.keys()
        ):
            raise ValueError("All bundled skills are required")
        desired = {
            name: available[name] if action != "uninstall" and available else None
            for name in SKILL_REFERENCES
        }
        self._check_parents()
        if action == "install":
            self.skills.mkdir(parents=True, exist_ok=True)
        if not self.agents.is_dir():
            return f"Bundled skills are already absent at {self.skills}"

        # Use the original review-pr lock for compatibility with its installer.
        with _locked(self.agents / ".review-pr.lock"):
            if _exists(self.pending):
                self._rollback()
            self._recover_legacy()
            installed = self._installed()
            existing = any(bundle is not None for bundle in installed.values())
            if action == "uninstall" and not existing:
                return f"Bundled skills are already absent at {self.skills}"

            if installed == desired:
                return f"Bundled skills are already current at {self.skills}"
            self._deploy(installed, desired)
            verb = "Updated" if existing else "Installed"
            if action == "uninstall":
                verb = "Uninstalled"
            return f"{verb} bundled skills at {self.skills}"

    def _deploy(
        self, installed: dict[str, Bundle | None], desired: dict[str, Bundle | None]
    ) -> None:
        changes = [name for name in installed if installed[name] != desired[name]]
        with TemporaryDirectory(
            prefix=".pr-review-stage-", dir=self.agents
        ) as temporary:
            stage = Path(temporary) / "transaction"
            stage.mkdir()
            (stage / "backup").mkdir()
            (stage / "removed").mkdir()
            plan = {
                name: {
                    "before": _record(installed[name]),
                    "after": _record(desired[name]),
                }
                for name in changes
            }
            for name in changes:
                bundle = desired[name]
                if bundle is not None:
                    _stage_bundle(stage / "new" / name, bundle)
            (stage / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
            if self._installed() != installed:
                raise ReviewSkillError("Installation changed during staging")

            stage.rename(self.pending)
            try:
                for name in changes:
                    target = self.skills / name
                    if _managed(target, name) != installed[name]:
                        raise ReviewSkillError(f"Installation changed at {target}")
                    if installed[name] is not None:
                        target.rename(self.pending / "backup" / name)
                    if desired[name] is not None:
                        if _exists(target):
                            raise ReviewSkillError(
                                f"Destination became occupied at {target}"
                            )
                        (self.pending / "new" / name).rename(target)
                if self._installed() != desired:
                    raise ReviewSkillError(
                        "Installed skills differ from the intended package"
                    )
                self.pending.rename(stage)
            except BaseException:
                if _exists(self.pending):
                    self._rollback()
                raise

    def _rollback(self) -> None:
        for directory in (
            self.pending,
            self.pending / "backup",
            self.pending / "removed",
        ):
            if is_link(directory) or not directory.is_dir():
                raise ReviewSkillError(f"Invalid interrupted deployment at {directory}")
        plan_file = self.pending / "plan.json"
        if is_link(plan_file) or not plan_file.is_file():
            raise ReviewSkillError(f"Invalid recovery plan at {plan_file}")
        plan = json.loads(plan_file.read_bytes())
        if (
            not isinstance(plan, dict)
            or not plan
            or plan.keys() - SKILL_REFERENCES.keys()
            or any(
                not isinstance(change, dict)
                or change.keys() != {"before", "after"}
                or any(
                    state is not None and not isinstance(state, dict)
                    for state in change.values()
                )
                for change in plan.values()
            )
        ):
            raise ReviewSkillError(f"Invalid recovery plan at {plan_file}")
        for name, change in plan.items():
            target = self.skills / name
            backup = self.pending / "backup" / name
            staged = self.pending / "new" / name
            removed = self.pending / "removed" / name
            before, after = change["before"], change["after"]
            previous = _record(_managed(backup, name))
            unpublished = _exists(staged)
            # Atomic renames record progress even if rollback itself is interrupted.
            # An untouched or restored destination can belong to another installer.
            if previous is None and (
                before is not None or unpublished or _exists(removed)
            ):
                continue
            current = _record(_managed(target, name))
            expected = None if unpublished else after
            if previous != before or current not in (None, expected):
                raise ReviewSkillError(
                    f"Cannot safely recover installation at {target}"
                )
            if current is not None:
                target.rename(removed)
            if previous is not None:
                backup.rename(target)
        self._discard(self.pending)


def _record(bundle: Bundle | None) -> dict[str, object] | None:
    return _manifest(bundle) if bundle is not None else None


def _managed(directory: Path, name: str) -> Bundle | None:
    if not _exists(directory):
        return None
    try:
        files = read_tree(directory)
        recorded = json.loads(files.pop(f".{name}-install.json"))
        bundle = validate_files(files, name, allow_previous_layout=True)
        if recorded != _manifest(bundle):
            raise ReviewSkillError("Contents differ from the installation manifest")
    except (KeyError, ValueError, ReviewSkillError) as error:
        raise ReviewSkillError(
            f"Conflicting installation at {directory}. It is unmanaged or modified."
        ) from error
    return bundle


def _stage_bundle(stage: Path, bundle: Bundle) -> None:
    stage.mkdir(parents=True)
    for name, content in bundle.files.items():
        target = stage / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
    (stage / f".{bundle.name}-install.json").write_text(
        json.dumps(_manifest(bundle), indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    if _managed(stage, bundle.name) != bundle:
        raise ReviewSkillError("Staged skill differs from the intended bundle")

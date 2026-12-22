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
    MANIFEST,
    NAME,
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
        "name": NAME,
        "version": bundle.version,
        "files": bundle.checksums,
    }


def _managed(directory: Path) -> Bundle:
    try:
        files = read_tree(directory)
        recorded = json.loads(files.pop(MANIFEST))
        bundle = validate_files(files)
        if recorded != _manifest(bundle):
            raise ReviewSkillError("Contents differ from the installation manifest")
    except (KeyError, ValueError, ReviewSkillError) as error:
        raise ReviewSkillError(
            f"Conflicting installation at {directory}. It is unmanaged or modified."
        ) from error
    return bundle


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
        self.target = self.skills / NAME
        self.backup = self.agents / f".{NAME}.previous"

    def _check_parents(self) -> None:
        for directory in (self.agents, self.skills):
            if _exists(directory) and (is_link(directory) or not directory.is_dir()):
                raise ReviewSkillError(f"Expected a regular directory at {directory}")

    def status(self, available: Bundle) -> str:
        self._check_parents()
        prefix = f"{self.target}\nAvailable {available.version}"
        recovery = (
            "\nInterrupted update pending recovery." if _exists(self.backup) else ""
        )
        if not _exists(self.target):
            return f"{prefix}\nSkill absent at destination.{recovery}"
        try:
            installed = _managed(self.target)
        except ReviewSkillError as error:
            return f"{prefix}\n{error}{recovery}"
        comparison = (
            "current" if installed == available else "differs from available package"
        )
        return f"{prefix}\nInstalled {installed.version} ({comparison}).{recovery}"

    def _discard(self, directory: Path) -> None:
        # Move out of the discovery path before deleting any skill files.
        with TemporaryDirectory(
            prefix=f".{NAME}-cleanup-", dir=self.agents
        ) as temporary:
            directory.rename(Path(temporary) / NAME)

    def _recover(self) -> None:
        if not _exists(self.backup):
            return
        _managed(self.backup)
        if _exists(self.target):
            _managed(self.target)
            self._discard(self.backup)
        else:
            self.backup.rename(self.target)

    def mutate(self, action: str, available: Bundle | None = None) -> str:
        self._check_parents()
        if action == "install":
            self.skills.mkdir(parents=True, exist_ok=True)
        if not self.skills.is_dir():
            return self._missing(action)
        with _locked(self.agents / f".{NAME}.lock"):
            self._recover()
            installed = _managed(self.target) if _exists(self.target) else None
            if action == "uninstall":
                if installed is None:
                    return self._missing(action)
                self._discard(self.target)
                return f"Uninstalled {NAME} {installed.version} from {self.target}"
            if available is None:
                raise ValueError("A bundle is required for installation or update")
            if installed == available:
                return f"{NAME} {available.version} is already current at {self.target}"
            if action == "install" and installed:
                raise ReviewSkillError(
                    f"{NAME} {installed.version} is installed at {self.target}. Run update."
                )
            if action == "update" and installed is None:
                return self._missing(action)
            self._deploy(available, previous=installed)
            verb = "Updated" if installed else "Installed"
            return f"{verb} {NAME} {available.version} at {self.target}"

    def _missing(self, action: str) -> str:
        if action == "update":
            raise ReviewSkillError(f"No installation at {self.target}. Run install.")
        return f"{NAME} is already absent at {self.target}"

    def _deploy(self, bundle: Bundle, *, previous: Bundle | None) -> None:
        with TemporaryDirectory(prefix=f".{NAME}-stage-", dir=self.agents) as temporary:
            stage = Path(temporary) / NAME
            stage.mkdir()
            for name, content in bundle.files.items():
                target = stage / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(content)
            (stage / MANIFEST).write_text(
                json.dumps(_manifest(bundle), indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
            if _managed(stage) != bundle:
                raise ReviewSkillError("Staged skill differs from the intended bundle")
            current = _managed(self.target) if _exists(self.target) else None
            if current != previous or _exists(self.backup):
                raise ReviewSkillError(
                    f"Installation changed during staging at {self.target}"
                )
            if previous is not None:
                self.target.rename(self.backup)
            try:
                if _exists(self.target):
                    raise ReviewSkillError(
                        f"Destination became occupied at {self.target}"
                    )
                stage.rename(self.target)
            except BaseException:
                if previous is not None and not _exists(self.target):
                    self.backup.rename(self.target)
                raise
            if previous is not None:
                self._discard(self.backup)

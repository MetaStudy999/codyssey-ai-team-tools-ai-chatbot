"""One-time, same-volume SQLite safety snapshot for the approved KP release.

The SQLite backup API captures committed data including WAL pages. No backup
contents or credentials are logged; no network or schema change is performed.
"""

from contextlib import closing
import os
from pathlib import Path
import shutil
import sqlite3
import stat
import tempfile
from time import monotonic

RELEASE = "kp20261216"
VOLUME = Path("/app/data")


def _validate_backup(path: Path) -> int:
    """Read back the snapshot, reject corrupt or unexpectedly exposed files."""
    if (
        path.is_symlink()
        or not path.is_file()
        or stat.S_IMODE(path.stat().st_mode) & 0o077
    ):
        raise RuntimeError("unsafe release backup file")
    with closing(
        sqlite3.connect(
            path.resolve().as_uri() + "?mode=ro", uri=True, timeout=2
        )
    ) as db:
        if db.execute("PRAGMA integrity_check").fetchone() != ("ok",):
            raise RuntimeError("release backup integrity check failed")
        if db.execute("PRAGMA foreign_key_check").fetchone() is not None:
            raise RuntimeError("release backup foreign-key check failed")
        return db.execute(
            "SELECT count(*) FROM sqlite_master WHERE type='table' AND name"
            " NOT LIKE 'sqlite_%'"
        ).fetchone()[0]


def backup_existing_database(path: Path) -> dict:
    """릴리스 스냅샷 하나를 원자적으로 게시하고 덮어쓰지 않는다."""
    if not path.exists():
        return {"status": "new_database"}
    if path.is_symlink() or not path.is_file():
        raise RuntimeError("unsafe release database path")

    folder = path.parent / "b71-backups"
    folder.mkdir(mode=0o700, exist_ok=True)
    if (
        folder.is_symlink()
        or not folder.is_dir()
        or stat.S_IMODE(folder.stat().st_mode) & 0o077
    ):
        raise RuntimeError("unsafe release backup directory")
    destination = folder / f"{path.name}.{RELEASE}.sqlite3"

    if destination.exists() or destination.is_symlink():
        return {
            "status": "reused",
            "tables": _validate_backup(destination),
            "bytes": destination.stat().st_size,
        }

    # Limit the operation and reserve headroom for the live SQLite database.
    deadline = monotonic() + 30
    with closing(
        sqlite3.connect(
            path.resolve().as_uri() + "?mode=ro", uri=True, timeout=2
        )
    ) as source:
        pages = source.execute("PRAGMA page_count").fetchone()[0]
        page_size = source.execute("PRAGMA page_size").fetchone()[0]
        if (
            shutil.disk_usage(folder).free
            < pages * page_size + 10 * 1024 * 1024
        ):
            raise RuntimeError("insufficient release backup space")

        fd, temporary_name = tempfile.mkstemp(
            prefix=".kp-", suffix=".tmp", dir=folder
        )
        os.close(fd)  # mkstemp creates a private 0600 file.
        temporary = Path(temporary_name)

        def check_deadline(_status, _remaining, _total):
            """백업 진행 중 허용된 시간 상한을 확인한다."""
            if monotonic() >= deadline:
                raise TimeoutError("release backup exceeded time limit")

        try:
            with closing(sqlite3.connect(temporary, timeout=2)) as snapshot:
                source.backup(
                    snapshot, pages=128, progress=check_deadline, sleep=0.05
                )
            tables = _validate_backup(temporary)
            with temporary.open("rb") as stream:
                os.fsync(stream.fileno())
            # A hard link is atomic and fails rather than replacing an existing
            # snapshot.
            os.link(temporary, destination)
            directory_fd = os.open(folder, os.O_RDONLY)
            try:
                os.fsync(directory_fd)
            finally:
                os.close(directory_fd)
            return {
                "status": "created",
                "tables": tables,
                "bytes": destination.stat().st_size,
            }
        finally:
            temporary.unlink(missing_ok=True)


def prepare_release_database(path: Path) -> dict | None:
    """Only the persistent container path uses this release gate."""
    if path.is_relative_to(VOLUME):
        return backup_existing_database(path)
    return None

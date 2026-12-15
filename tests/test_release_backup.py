"""Release snapshot: isolated SQLite only, no production path or credentials."""
from contextlib import closing
import os
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from chatbot.release_backup import RELEASE, backup_existing_database
from chatbot.store import initialize


class ReleaseBackupTests(unittest.TestCase):
    def setUp(self):
        self.root = self.enterContext(TemporaryDirectory())
        self.path = Path(self.root) / "fixture.sqlite3"

    def test_snapshot_captures_committed_wal_and_preserves_original(self):
        initialize(self.path)
        with closing(sqlite3.connect(self.path)) as source:
            source.execute("PRAGMA journal_mode=WAL")
            source.execute("INSERT INTO users(name) VALUES ('fixture')")
            source.commit()
            result = backup_existing_database(self.path)
            self.assertEqual(result["status"], "created")
            self.assertEqual(result["tables"], 18)
            target = self.path.parent / "b71-backups" / f"{self.path.name}.{RELEASE}.sqlite3"
            self.assertEqual(os.stat(target).st_mode & 0o777, 0o600)
            with closing(sqlite3.connect(target)) as restored:
                self.assertEqual(restored.execute("SELECT name FROM users").fetchall(), [("fixture",)])
                self.assertEqual(restored.execute("PRAGMA integrity_check").fetchone(), ("ok",))
                self.assertEqual(restored.execute("PRAGMA foreign_key_check").fetchall(), [])
            source.execute("INSERT INTO users(name) VALUES ('later')")
            source.commit()
            self.assertEqual(backup_existing_database(self.path)["status"], "reused")
            with closing(sqlite3.connect(target)) as restored:
                self.assertEqual(restored.execute("SELECT name FROM users").fetchall(), [("fixture",)])
            self.assertEqual(source.execute("SELECT count(*) FROM users").fetchone(), (2,))

    def test_fresh_database_no_backup(self):
        self.assertEqual(backup_existing_database(self.path), {"status": "new_database"})
        self.assertFalse((self.path.parent / "b71-backups").exists())

    def test_corrupt_source_fails_closed_without_published_backup(self):
        self.path.write_bytes(b"not a database")
        with self.assertRaises(sqlite3.DatabaseError):
            backup_existing_database(self.path)
        self.assertEqual(self.path.read_bytes(), b"not a database")
        self.assertFalse(list((self.path.parent / "b71-backups").glob("*.sqlite3")))

    def test_unsafe_directory_is_rejected(self):
        initialize(self.path)
        folder = self.path.parent / "b71-backups"
        folder.mkdir(mode=0o755)
        with self.assertRaises(RuntimeError):
            backup_existing_database(self.path)
        self.assertEqual(list(folder.iterdir()), [])

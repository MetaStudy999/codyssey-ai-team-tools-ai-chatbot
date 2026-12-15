"""Synthetic database tests for the additive database naming improvement."""
from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import unittest

from chatbot.readable_views import READABLE_VIEWS
from chatbot.store import connect, initialize, SCHEMA


class ReadableViewTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "fixture.sqlite3"

    def old_schema_with_data(self):
        """Seed the previous physical schema, without the new views."""
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("PRAGMA foreign_keys=ON")
            db.executescript(SCHEMA)
            db.execute("INSERT INTO users VALUES (1, 'synthetic-customer'), (2, 'synthetic-owner')")
            db.execute("INSERT INTO credentials VALUES (1, X'01', X'02', 10)")
            db.execute("INSERT INTO sessions VALUES ('synthetic-session-hash', 1, 1234)")
            db.execute("INSERT INTO member_requests(id,user_id,requested_role,state,created_at) VALUES (1,1,'customer','pending','fixture')")
            db.execute("INSERT INTO member_audit VALUES (1,2,1,'approved','{}','{}','fixture','fixture','fixture')")
            db.execute("INSERT INTO ai_access VALUES (1,1)")
            db.execute("INSERT INTO live_call_reservations VALUES (1,1,'fixture')")
            db.execute("INSERT INTO chats VALUES (1,1,'fixture','question','answer')")
            db.execute("INSERT INTO stores VALUES (1,2,'fixture store','')")
            db.execute("INSERT INTO store_requests VALUES (1,1,1,'fixture','order','pending','{}','{}','fixture','fixture')")

    def physical_snapshot(self, db):
        """Capture physical DDL and all rows, but not virtual view metadata."""
        physical = db.execute(
            "SELECT type,name,sql FROM sqlite_master WHERE type IN ('table','index') ORDER BY type,name"
        ).fetchall()
        rows = {name: db.execute(f'SELECT * FROM "{name}" ORDER BY rowid').fetchall()
                for kind, name, _ in physical if kind == "table"}
        return physical, rows

    def test_existing_database_data_and_physical_schema_unchanged(self):
        self.old_schema_with_data()
        with connect(self.path) as db:
            before = self.physical_snapshot(db)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='view'").fetchone(), (0,))
        initialize(self.path)
        initialize(self.path)
        with connect(self.path) as db:
            self.assertEqual(self.physical_snapshot(db), before)
            self.assertEqual(db.execute("PRAGMA integrity_check").fetchone(), ("ok",))
            self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])
            self.assertEqual(db.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table'").fetchone(), (18,))
            self.assertEqual(len(READABLE_VIEWS), 8)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='view'").fetchone(), (8,))
            for name, (table, _) in READABLE_VIEWS.items():
                with self.subTest(view=name):
                    old = db.execute(f"SELECT * FROM {table}")
                    new = db.execute(f"SELECT * FROM {name}")
                    self.assertEqual(old.description, new.description)
                    self.assertEqual(old.fetchall(), new.fetchall())

    def test_fresh_database_and_read_only_views(self):
        initialize(self.path)
        with connect(self.path) as db:
            for name in READABLE_VIEWS:
                with self.subTest(view=name):
                    self.assertEqual(db.execute(f"SELECT COUNT(*) FROM {name}").fetchone(), (0,))
                    with self.assertRaisesRegex(sqlite3.OperationalError, "cannot modify"):
                        db.execute(f"DELETE FROM {name}")

    def test_old_binary_sql_remains_compatible_and_views_follow_writes(self):
        self.old_schema_with_data()
        initialize(self.path)
        with connect(self.path) as db:
            db.executescript(SCHEMA)  # Same physical DDL as the previous release.
            db.execute("UPDATE chats SET answer = 'updated' WHERE id = 1")
            self.assertEqual(db.execute("SELECT answer FROM chat_messages WHERE id = 1").fetchone(), ("updated",))
            db.execute("INSERT INTO live_call_reservations VALUES (2,1,'fixture')")
            self.assertEqual(db.execute("SELECT COUNT(*) FROM ai_call_reservations").fetchone(), (2,))

    def test_conflicting_table_is_not_replaced_and_partial_views_roll_back(self):
        self.old_schema_with_data()
        with connect(self.path) as db:
            db.execute("CREATE TABLE chat_messages (value TEXT)")
            db.execute("INSERT INTO chat_messages VALUES ('keep')")
        with self.assertRaisesRegex(RuntimeError, "conflicting readable database view: chat_messages"):
            initialize(self.path)
        with connect(self.path) as db:
            self.assertEqual(db.execute("SELECT value FROM chat_messages").fetchone(), ("keep",))
            self.assertEqual(db.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='view'").fetchone(), (0,))

    def test_conflicting_view_is_not_replaced(self):
        self.old_schema_with_data()
        with connect(self.path) as db:
            db.execute("CREATE VIEW chat_messages AS SELECT id FROM chats")
        with self.assertRaisesRegex(RuntimeError, "conflicting readable database view: chat_messages"):
            initialize(self.path)
        with connect(self.path) as db:
            self.assertEqual(db.execute("SELECT * FROM chat_messages").fetchall(), [(1,)])
            self.assertEqual(db.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='view'").fetchone(), (1,))

"""Isolated, synthetic acceptance checks; no real AI, production DB or account."""
import itertools
import sqlite3
import tempfile
import unittest
from pathlib import Path

from chatbot.business import can_transition_owner_request
from chatbot.membership import MembershipApplicationRow, can_decide
from chatbot.store import ChatStore, connect, initialize


class KnowledgeImprovementTests(unittest.TestCase):
    def test_owner_transition_matrix(self):
        states = ("pending", "accepted", "rejected", "completed", "cancelled")
        transitions = {("pending", "accepted"), ("pending", "rejected"),
                       ("accepted", "completed"), ("accepted", "cancelled")}
        for current, desired in itertools.product(states, repeat=2):
            with self.subTest(current=current, desired=desired):
                self.assertEqual(can_transition_owner_request(current, desired),
                                 current == desired or (current, desired) in transitions)

    def test_approval_scope_and_self_approval(self):
        applicant = MembershipApplicationRow(1, 20, "customer", 7, "", "", "pending")
        for role, store, actor_id, allowed in (
            ("store_owner", 7, 10, True), ("store_owner", 8, 10, False),
            ("store_owner", 7, 20, False), ("system_admin", 7, 10, False),
            ("super_admin", 7, 10, False),
        ):
            self.assertEqual(can_decide(dict(role=role, store_id=store, user_id=actor_id,
                                            status="approved"), applicant), allowed)

    def test_corrupt_submission_link_cannot_expose_other_users_chat(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "fixture.db"
            initialize(path)
            with connect(path) as db:
                db.executemany("INSERT INTO users(id,name) VALUES (?,?)", [(1,"a"),(2,"b")])
                chat_id = ChatStore(db).save(2, "private question", "private answer")[0]
                # Individually valid FKs can still form an invalid cross-user link.
                db.execute("INSERT INTO chat_submissions VALUES (?,?,?)", (1,"bad-link",chat_id))
                self.assertIsNone(ChatStore(db).find_submission(1,"bad-link"))

    def test_backup_restore_and_reinitialize_preserve_all_eighteen_tables(self):
        with tempfile.TemporaryDirectory() as root:
            src, dst = Path(root)/"source.db", Path(root)/"restore.db"
            initialize(src)
            with connect(src) as db:
                db.execute("INSERT INTO users(id,name) VALUES (1,'fixture')")
                ChatStore(db).save(1,"question","answer","fixture-id")
            with sqlite3.connect(src) as original, sqlite3.connect(dst) as replica:
                original.backup(replica)
                before = list(original.iterdump())
            initialize(dst)
            with sqlite3.connect(dst) as db:
                self.assertEqual(list(db.iterdump()), before)
                self.assertEqual(db.execute("PRAGMA integrity_check").fetchone(), ("ok",))
                self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])
                self.assertEqual(db.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table'").fetchone(), (18,))

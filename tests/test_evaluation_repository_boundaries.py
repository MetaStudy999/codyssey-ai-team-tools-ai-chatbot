"""EV22 acceptance: no production data, API calls or credentials."""
import ast
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from chatbot import repositories as repo
from chatbot.store import ChatStore, connect, initialize

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "src/backend/chatbot"
ROUTE_MODULES = ("app", "business", "admin_overview", "shops", "membership")


class EvaluationRepositoryTests(unittest.TestCase):
    def test_route_query_boundary(self):
        # Transactions stay with the caller; actual SQL reads/writes have named repository methods.
        inspected = 0
        for module in ROUTE_MODULES:
            tree = ast.parse((BACKEND / (module + ".py")).read_text(encoding="utf-8"))
            for fn in ast.walk(tree):
                if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                if not any(isinstance(d, ast.Call) and isinstance(d.func, ast.Attribute)
                           and isinstance(d.func.value, ast.Name) and d.func.value.id == "app"
                           and d.func.attr in {"get", "post", "put", "patch", "delete"}
                           for d in fn.decorator_list):
                    continue
                inspected += 1
                for call in ast.walk(fn):
                    if not isinstance(call, ast.Call) or not isinstance(call.func, ast.Attribute):
                        continue
                    if call.func.attr not in {"execute", "executemany", "executescript"}:
                        continue
                    self.assertTrue(
                        call.func.attr == "execute" and len(call.args) == 1
                        and isinstance(call.args[0], ast.Constant)
                        and call.args[0].value in {"BEGIN", "BEGIN IMMEDIATE"},
                        f"{module}.{fn.name}: unexpected direct query")
        self.assertGreaterEqual(inspected, 20)

    def test_repository_writes_are_caller_owned_and_rollback(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "fixture.db"
            initialize(path)
            with connect(path) as db:
                db.execute("INSERT INTO users(id,name) VALUES (1,'fixture')")
                ChatStore(db).save(1, "existing question", "existing answer")
            with self.assertRaisesRegex(RuntimeError, "fixture rollback"):
                with connect(path) as db:
                    db.execute("BEGIN IMMEDIATE")
                    repo.claim_admin(db, 1)
                    repo.set_ai_access(db, 1, True)
                    repo.set_ai_cap(db, 2)
                    raise RuntimeError("fixture rollback")
            with connect(path) as db:
                self.assertFalse(repo.admin_claimed(db))
                self.assertIsNone(repo.ai_access_row(db, 1))
                self.assertIsNone(db.execute("SELECT cap FROM ai_admin_limit").fetchone())
                self.assertEqual(ChatStore(db).list_for_user(1)[0][2:], ("existing question", "existing answer"))
                self.assertEqual(db.execute("PRAGMA integrity_check").fetchone(), ("ok",))
                self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])

    def test_repository_member_and_request_scope(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "fixture.db"
            initialize(path)
            with connect(path) as db:
                db.executemany("INSERT INTO users(id,name) VALUES (?,?)",
                               [(1,"owner1"), (2,"owner2"), (3,"customer1"), (4,"customer2")])
                sid1 = repo.insert_store(db, 1, "first", "")
                sid2 = repo.insert_store(db, 2, "second", "")
                db.executemany("INSERT INTO member_accounts(user_id,role,status,store_id) VALUES (?,?,?,?)",
                               [(1,"store_owner","approved",sid1), (2,"store_owner","approved",sid2),
                                (3,"customer","approved",sid1), (4,"customer","approved",sid2)])
                me = {"role":"store_owner", "store_id":sid1}
                self.assertEqual(repo.member_ids(db, me, 0, "", "", ""), [(3,"customer1")])
                with self.assertRaises(ValueError):
                    repo.member_ids(db, {"role":"customer","store_id":sid1}, 0, "", "", "")
                rid = repo.insert_request(db, sid1, 3, "fixture-key", "order", "{}", "{}", "2026-12-17T00:00:00+00:00")
                self.assertIsNotNone(repo.customer_request(db, rid, 3))
                self.assertIsNone(repo.customer_request(db, rid, 4))
                self.assertIsNotNone(repo.owner_request(db, rid, sid1))
                self.assertIsNone(repo.owner_request(db, rid, sid2))
                self.assertEqual(repo.customer_requests(db, 4, sid1), [])
                self.assertEqual(repo.owner_requests(db, sid2), [])

    def test_pinned_deployed_contract_and_protected_files(self):
        source = os.environ.get("B71_EV22_BASE")
        if not source:
            self.skipTest("exact deployed reference is supplied by KP acceptance CI")
        old = Path(source).resolve()
        def contract(root):
            code = ("import json; from pathlib import Path; from chatbot.app import create_app; "
                    "from chatbot.settings import Settings; "
                    "print(json.dumps(create_app(Settings(Path('unused.db'))).openapi(),sort_keys=True))")
            return json.loads(subprocess.check_output([sys.executable, "-c", code], cwd=root, text=True))
        self.assertEqual(contract(ROOT), contract(old))
        # Derive protected paths from the actual pinned Git tree instead of
        # assuming a design asset filename. Every existing tracked file outside
        # this exact task allowlist must remain byte-identical, including images.
        allowed_changes = {
            ".github/workflows/b71-kp-acceptance.yml",
            "README.md",
            "docs/evaluation/EVALUATION_GUIDE.md",
            "docs/evaluation/b71-22-item-readiness-20261217.md",
            "docs/evaluation/external-verification.md",
            "docs/progress.md",
            "harness/records/B71-EV22-20261217.md",
            "harness/tasks.json",
            "harness/validate.cjs",
            "harness/validate.test.cjs",
            "src/backend/chatbot/admin_overview.py",
            "src/backend/chatbot/app.py",
            "src/backend/chatbot/business.py",
            "src/backend/chatbot/membership.py",
            "src/backend/chatbot/repositories.py",
            "src/backend/chatbot/shops.py",
            "tests/test_evaluation_repository_boundaries.py",
            # Explicit 2026-12-18 response-fallback scope; all other pinned files stay protected.
            "src/backend/chatbot/provider.py",
            "src/backend/chatbot/settings.py",
            "src/frontend/chat.js",
            "src/frontend/chat.css",
            "src/frontend/chat.html",
            ".env.example",
            "tests/test_ai_fallback.py",
            "tests/test_ai_fallback_browser.py",
            "harness/records/B71-AUTO-RESPONSE-20261218.md",
        }
        def tracked(root):
            raw = subprocess.check_output(["git", "ls-files", "-z"], cwd=root)
            return {os.fsdecode(p) for p in raw.split(b"\0") if p}
        before, after = tracked(old), tracked(ROOT)
        self.assertTrue(before, "pinned baseline must be a populated Git checkout")
        self.assertFalse(before - after, "no baseline tracked file may disappear")
        self.assertLessEqual(after - before, allowed_changes, "unexpected new files")
        for path in sorted(before - allowed_changes):
            with self.subTest(path=path):
                self.assertEqual((ROOT / path).read_bytes(), (old / path).read_bytes())


if __name__ == "__main__":
    unittest.main()

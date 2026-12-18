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
ROUTE_MODULES = ("app", "auth_routes", "admin_routes", "chat_routes", "web_routes",
                 "business", "admin_overview", "shops", "membership", "api_catalog", "swagger_docs")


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
                           and isinstance(d.func.value, ast.Name) and d.func.value.id in {"app", "router"}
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


    def test_feature_routers_and_app_isolation(self):
        from unittest.mock import patch
        from fastapi import APIRouter, FastAPI
        from chatbot.app import create_app
        from chatbot.settings import Settings
        from chatbot.membership import MemberError
        from chatbot.auth import AccountStateError

        included = []
        original = FastAPI.include_router

        def include(app, router, *args, **kwargs):
            self.assertIsInstance(router, APIRouter)
            included.append(router)
            return original(app, router, *args, **kwargs)

        with tempfile.TemporaryDirectory() as work:
            with patch.object(FastAPI, "include_router", include):
                first = create_app(Settings(Path(work) / "first.db"))
                second = create_app(Settings(Path(work) / "second.db"))
        self.assertEqual(len(included), 20)
        self.assertEqual([len(r.routes) for r in included[:10]],
                         [17, 6, 4, 2, 5, 1, 8, 9, 1, 4])
        self.assertEqual(len({id(r) for r in included}), 20)
        self.assertTrue(all(left.endpoint is not right.endpoint
                            for a, b in zip(included[:10], included[10:])
                            for left, right in zip(a.routes, b.routes)))
        self.assertEqual(first.openapi(), second.openapi())
        self.assertIsNot(first.state, second.state)
        for app in (first, second):
            self.assertIn(MemberError, app.exception_handlers)
            self.assertIn(AccountStateError, app.exception_handlers)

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

        router_ref = os.environ.get("B71_API_ROUTER_BASE")
        if router_ref:
            baseline = Path(router_ref).resolve()
            self.assertEqual(
                subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=baseline, text=True).strip(),
                "1fd3fb321c0b36cf60a07fa3480635bd7e76a711",
            )
            backend = "src/backend/chatbot/"
            modules = (
                "web_routes", "auth_routes", "admin_routes", "chat_routes", "shops",
                "admin_overview", "membership", "business", "api_catalog", "swagger_docs",
            )
            added = {"harness/records/B71-APIROUTER-20261218.md"}
            edited = {backend + name + ".py" for name in (*modules, "app")} | {
                "README.md", "tests/test_evaluation_repository_boundaries.py",
                ".github/workflows/b71-kp-acceptance.yml",
                "harness/tasks.json", "harness/validate.cjs",
            }
            previous, current = tracked(baseline), tracked(ROOT)
            self.assertEqual(current, previous | added)
            self.assertTrue(edited <= previous)
            for path in sorted(previous - edited):
                with self.subTest(protected=path):
                    self.assertEqual((ROOT / path).read_bytes(), (baseline / path).read_bytes())

            def endpoints(root, module, receiver):
                tree = ast.parse((root / backend / (module + ".py")).read_text(encoding="utf-8"))
                result = []
                for fn in ast.walk(tree):
                    if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        continue
                    for dec in fn.decorator_list:
                        if (isinstance(dec, ast.Call) and isinstance(dec.func, ast.Attribute)
                                and isinstance(dec.func.value, ast.Name)
                                and dec.func.value.id == receiver
                                and dec.func.attr in {"get", "post", "put", "patch", "delete"}):
                            # Only the decorator receiver may change; URL, method,
                            # handler signature and complete body must remain identical.
                            dec.func.value.id = "route"
                            result.append(ast.dump(fn, include_attributes=False))
                return result

            for module in modules:
                with self.subTest(module=module):
                    prior = endpoints(baseline, module, "app")
                    self.assertTrue(prior)
                    self.assertEqual(endpoints(ROOT, module, "app"), [])
                    self.assertEqual(endpoints(ROOT, module, "router"), prior)
            self.assertEqual(contract(ROOT), contract(baseline))
            return

        swagger_ref = os.environ.get("B71_SWAGGER_BASE")
        if swagger_ref:
            baseline = Path(swagger_ref).resolve()
            self.assertEqual(subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=baseline, text=True).strip(),
                             "4175d783d8907c2cf9555f8bfc788de1f5d8f279")
            added = {
                "src/backend/chatbot/swagger_docs.py",
                "scripts/install_swagger_assets.py",
                "tests/test_swagger_ui.py",
                "harness/records/B71-SWAGGER-20261218.md",
            }
            edited = {
                ".dockerignore",
                "src/backend/chatbot/app.py",
                "Dockerfile",
                "README.md",
                ".github/workflows/b71-kp-acceptance.yml",
                "tests/test_evaluation_repository_boundaries.py",
                "harness/tasks.json",
                "harness/validate.cjs",
            }
            previous, current = tracked(baseline), tracked(ROOT)
            self.assertEqual(current, previous | added)
            for path in sorted(previous - edited):
                with self.subTest(protected=path):
                    self.assertEqual((ROOT / path).read_bytes(), (baseline / path).read_bytes())
            self.assertEqual(contract(ROOT), contract(baseline))
            return
        # A later, expressly approved app-only split compares against the actual
        # latest main, while CI separately reruns this historical check on 4edc6fa.
        split_ref = os.environ.get("B71_APP_SPLIT_BASE")
        if split_ref:
            baseline = Path(split_ref).resolve()
            self.assertEqual(
                subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=baseline, text=True).strip(),
                "f709c71c116b62ff433cd3de404eb01074a282c8",
            )
            modules = (
                "app_lifespan", "http_support", "http_middleware", "schemas",
                "web_routes", "auth_routes", "admin_routes", "chat_routes",
            )
            backend = "src/backend/chatbot/"
            added = {backend + name + ".py" for name in modules} | {
                "harness/records/B71-APP-SPLIT-MAIN-20261218.md",
            }
            edited = {
                backend + "app.py", "README.md",
                "tests/test_evaluation_repository_boundaries.py",
                ".github/workflows/b71-kp-acceptance.yml",
                "harness/tasks.json", "harness/validate.cjs",
            }
            previous, current = tracked(baseline), tracked(ROOT)
            self.assertEqual(current, previous | added)
            self.assertTrue(edited <= previous)
            for path in sorted(previous - edited):
                with self.subTest(protected=path):
                    self.assertEqual((ROOT / path).read_bytes(), (baseline / path).read_bytes())
            # Keep the 22 evaluation items and their historical evidence intact.
            original_readme = (baseline / "README.md").read_text(encoding="utf-8")
            candidate_readme = (ROOT / "README.md").read_text(encoding="utf-8")
            for start, end in (
                ("## 13. 장별 따라하기", "## 14. 실행 화면 및 시연"),
                ("### OCR 평가 체크리스트", "## 17. 트러블슈팅"),
            ):
                self.assertIn(original_readme[original_readme.index(start):original_readme.index(end)],
                              candidate_readme)
            # Preserve every existing function/class body, decorator and signature.
            def definitions(tree):
                return {node.name: ast.dump(node, include_attributes=False)
                        for node in ast.walk(tree)
                        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
            old_app = ast.parse((baseline / (backend + "app.py")).read_text(encoding="utf-8"))
            expected_defs = definitions(old_app)
            expected_defs.pop("create_app")
            moved = {}
            for module in modules:
                moved.update(definitions(ast.parse((BACKEND / (module + ".py")).read_text(encoding="utf-8"))))
            self.assertEqual(len(expected_defs), 46)
            for name, body in expected_defs.items():
                with self.subTest(moved_definition=name):
                    self.assertEqual(moved.get(name), body)
            self.assertLessEqual(len((BACKEND / "app.py").read_text().splitlines()), 80)
            self.assertEqual(contract(ROOT), contract(baseline))
            def registrations(root):
                code = ("import json; from pathlib import Path; from chatbot.app import create_app; "
                        "from chatbot.settings import Settings; "
                        "a=create_app(Settings(Path('unused.db'))); "
                        "print(json.dumps([(r.path, sorted(r.methods or []), r.name, "
                        "getattr(r,'include_in_schema',None)) for r in a.routes]))")
                return json.loads(subprocess.check_output([sys.executable, "-c", code], cwd=root, text=True))
            current_routes = registrations(ROOT)
            self.assertEqual(len(current_routes), 54)
            self.assertEqual(current_routes, registrations(baseline))
            self.assertEqual(len(contract(ROOT)["paths"]), 35)
            return
        # The expressly approved main integration may restore only the exact
        # main document/asset paths; check both immutable input trees, not just
        # a relaxed allowlist. Product-only PRs retain the original contract.
        main_ref = os.environ.get("B71_MAIN_REFERENCE")
        product_ref = os.environ.get("B71_PRODUCT_REFERENCE")
        self.assertEqual(bool(main_ref), bool(product_ref))
        if main_ref and product_ref:
            main_root, product_root = Path(main_ref), Path(product_ref)
            self.assertEqual(subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=main_root, text=True).strip(),
                             "bef6733a3b5cbe5ca0f01a10d8bbd69b482949dd")
            self.assertEqual(subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=product_root, text=True).strip(),
                             "a8c29dfa702a566dfc0039d670d653b4fd975807")
            main_files, product_files = tracked(main_root), tracked(product_root)
            main_only = {
                ".github/workflows/b71-harness-ledger.yml",
                "docs/design/README.md",
                "docs/design/admin-screen-approved.md",
                "docs/design/admin-screen-approved.webp",
                "docs/design/customer-screen-approved.md",
                "docs/design/customer-screen-approved.webp",
                "docs/design/design-brief.md",
                "docs/design/owner-screen-approved.md",
                "docs/design/owner-screen-approved.webp",
                "docs/design/prototype-source.html.gz",
                "docs/design/prototype.html",
                "docs/evidence/b71-product-merge-autodeploy-block-20261213.json",
                "docs/presentation/B71-MCP-DEMO-20261213.md",
            }
            self.assertEqual(main_files - product_files, main_only)
            self.assertEqual(tracked(ROOT), main_files | product_files)
            restored = main_only | {"docs/evaluation/answers.md"}
            for path in sorted(restored):
                with self.subTest(main_restored=path):
                    self.assertEqual((ROOT / path).read_bytes(), (main_root / path).read_bytes())
            product_delta = {
                "README.md", "docs/evaluation/EVALUATION_GUIDE.md",
                "docs/evaluation/evidence.md", "docs/evaluation/answers.md",
                ".github/workflows/b71-kp-acceptance.yml",
                "tests/test_evaluation_repository_boundaries.py",
            }
            for path in sorted(product_files - product_delta):
                with self.subTest(product_preserved=path):
                    self.assertEqual((ROOT / path).read_bytes(), (product_root / path).read_bytes())
            main_delta = {
                "docs/evaluation/reproduction.md",
                "docs/evaluation/traceability.md",
                "docs/progress.md",
                "README.md",
                "docs/engineering-design-standard.md",
                "docs/engineering-improvement-plan.md",
                "docs/evaluation/EVALUATION_GUIDE.md",
                "docs/evaluation/evidence.md",
                "docs/knowledge/README.md",
                "docs/knowledge/traceability.yaml",
                "docs/presentation/README.md",
                "harness/tasks.json",
                "harness/validate.cjs",
                "harness/validate.test.cjs",
            }
            for path in sorted(main_files - main_delta):
                with self.subTest(main_preserved=path):
                    self.assertEqual((ROOT / path).read_bytes(), (main_root / path).read_bytes())
            original_readme = (main_root / "README.md").read_text(encoding="utf-8")
            candidate_readme = (ROOT / "README.md").read_text(encoding="utf-8")
            for start, end in (
                ("## 13. 장별 따라하기", "## 14. 실행 화면 및 시연"),
                ("### OCR 평가 체크리스트", "## 17. 트러블슈팅"),
            ):
                preserved = original_readme[original_readme.index(start):original_readme.index(end)]
                self.assertIn(preserved, candidate_readme)
            for path in ("docs/evaluation/EVALUATION_GUIDE.md", "docs/evaluation/evidence.md"):
                prior = (main_root / path).read_text(encoding="utf-8").split("\n\n", 1)[1]
                self.assertIn(prior, (ROOT / path).read_text(encoding="utf-8"))
            # The historical deployed-reference contract below remains active.
            allowed_changes.update(restored | {"docs/evaluation/evidence.md"})
        before, after = tracked(old), tracked(ROOT)
        self.assertTrue(before, "pinned baseline must be a populated Git checkout")
        self.assertFalse(before - after, "no baseline tracked file may disappear")
        self.assertLessEqual(after - before, allowed_changes, "unexpected new files")
        for path in sorted(before - allowed_changes):
            with self.subTest(path=path):
                self.assertEqual((ROOT / path).read_bytes(), (old / path).read_bytes())


if __name__ == "__main__":
    unittest.main()

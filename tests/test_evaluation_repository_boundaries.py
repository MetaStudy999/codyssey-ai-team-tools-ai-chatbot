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
ROUTE_MODULES = (
    "app", "web_routes", "auth_routes", "admin_routes", "chat_routes",
    "business", "admin_overview", "shops", "membership", "admin_search",
    "admin_sql",
)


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
        # The expressly approved main integration may restore only the exact
        # main document/asset paths; check both immutable input trees, not just
        # a relaxed allowlist. Product-only PRs retain the original contract.
        main_ref = os.environ.get("B71_MAIN_REFERENCE")
        product_ref = os.environ.get("B71_PRODUCT_REFERENCE")
        self.assertEqual(bool(main_ref), bool(product_ref))
        quality_ref = os.environ.get("B71_QUALITY_BASE")
        integration_root = Path(quality_ref).resolve() if quality_ref else ROOT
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
            self.assertEqual(tracked(integration_root), main_files | product_files)
            restored = main_only | {"docs/evaluation/answers.md"}
            for path in sorted(restored):
                with self.subTest(main_restored=path):
                    self.assertEqual((integration_root / path).read_bytes(), (main_root / path).read_bytes())
            product_delta = {
                "README.md", "docs/evaluation/EVALUATION_GUIDE.md",
                "docs/evaluation/evidence.md", "docs/evaluation/answers.md",
                ".github/workflows/b71-kp-acceptance.yml",
                "tests/test_evaluation_repository_boundaries.py",
            }
            for path in sorted(product_files - product_delta):
                with self.subTest(product_preserved=path):
                    self.assertEqual((integration_root / path).read_bytes(), (product_root / path).read_bytes())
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
                    self.assertEqual((integration_root / path).read_bytes(), (main_root / path).read_bytes())
            original_readme = (main_root / "README.md").read_text(encoding="utf-8")
            candidate_readme = (integration_root / "README.md").read_text(encoding="utf-8")
            for start, end in (
                ("## 13. 장별 따라하기", "## 14. 실행 화면 및 시연"),
                ("### OCR 평가 체크리스트", "## 17. 트러블슈팅"),
            ):
                preserved = original_readme[original_readme.index(start):original_readme.index(end)]
                self.assertIn(preserved, candidate_readme)
            for path in ("docs/evaluation/EVALUATION_GUIDE.md", "docs/evaluation/evidence.md"):
                prior = (main_root / path).read_text(encoding="utf-8").split("\n\n", 1)[1]
                self.assertIn(prior, (integration_root / path).read_text(encoding="utf-8"))
            # The historical deployed-reference contract below remains active.
            allowed_changes.update(restored | {"docs/evaluation/evidence.md"})
        before, after = tracked(old), tracked(integration_root)
        self.assertTrue(before, "pinned baseline must be a populated Git checkout")
        self.assertFalse(before - after, "no baseline tracked file may disappear")
        self.assertLessEqual(after - before, allowed_changes, "unexpected new files")
        for path in sorted(before - allowed_changes):
            with self.subTest(path=path):
                self.assertEqual((integration_root / path).read_bytes(), (old / path).read_bytes())

    def test_quality_candidate_has_only_documentation_and_style_changes(self):
        """Compare the exact pre-refactor main snapshot with this candidate."""
        source = os.environ.get("B71_QUALITY_BASE")
        if not source:
            self.skipTest("exact quality reference is supplied by KP acceptance CI")
        old = Path(source).resolve()
        self.assertEqual(
            subprocess.check_output(
                ["git", "rev-parse", "HEAD"], cwd=old, text=True
            ).strip(),
            "4edc6fa914422dbecd2f522f87c87246893fb098",
        )
        modules = {
            "admin_overview", "api_catalog", "app", "auth",
            "browser_sessions", "business", "membership", "membership_admin",
            "provider", "release_backup", "repositories", "settings", "shops",
            "store",
        }
        allowed = {
            f"src/backend/chatbot/{module}.py" for module in modules
        } | {
            ".github/workflows/b71-kp-acceptance.yml",
            "tests/test_evaluation_repository_boundaries.py",
            "harness/tasks.json",
            "harness/validate.cjs",
            "harness/records/B71-PEP8-DOCSTRINGS-20261218.md",
        }

        def tracked(root):
            raw = subprocess.check_output(["git", "ls-files", "-z"], cwd=root)
            return {os.fsdecode(p) for p in raw.split(b"\0") if p}

        split_ref = os.environ.get("B71_APP_SPLIT_REFERENCE")
        quality_candidate = Path(split_ref).resolve() if split_ref else ROOT
        if split_ref:
            self.assertEqual(
                subprocess.check_output(
                    ["git", "rev-parse", "HEAD"],
                    cwd=quality_candidate, text=True
                ).strip(),
                "65a40a34f726fde557712dadba0130dd1fd8c845",
            )
        before, after = tracked(old), tracked(quality_candidate)
        self.assertFalse(before - after)
        self.assertLessEqual(after - before, allowed)
        for name in sorted(before - allowed):
            self.assertEqual((quality_candidate / name).read_bytes(), (old / name).read_bytes(), name)

        class StripDocstrings(ast.NodeTransformer):
            def strip(self, node):
                self.generic_visit(node)
                if ast.get_docstring(node) is not None:
                    node.body.pop(0)
                return node

            visit_Module = strip
            visit_ClassDef = strip
            visit_FunctionDef = strip
            visit_AsyncFunctionDef = strip

        def code(root, path):
            tree = ast.parse((root / path).read_text(encoding="utf-8"))
            return ast.dump(StripDocstrings().visit(tree))

        for module in modules:
            path = f"src/backend/chatbot/{module}.py"
            self.assertEqual(code(old, path), code(quality_candidate, path), path)

        def openapi(root):
            command = (
                "import json; from pathlib import Path; "
                "from chatbot.app import create_app; "
                "from chatbot.settings import Settings; "
                "print(json.dumps(create_app(Settings(Path('unused.db'))).openapi(),sort_keys=True))"
            )
            return json.loads(subprocess.check_output(
                [sys.executable, "-c", command], cwd=root, text=True
            ))

        self.assertEqual(openapi(old), openapi(quality_candidate))

    def test_app_split_preserves_pinned_behavior_and_protected_files(self):
        """Prove the moved code is identical to the pinned PR49 candidate."""
        source = os.environ.get("B71_APP_SPLIT_REFERENCE")
        if not source:
            self.skipTest("pinned split reference is supplied by KP acceptance CI")
        old = Path(source).resolve()
        self.assertEqual(
            subprocess.check_output(
                ["git", "rev-parse", "HEAD"], cwd=old, text=True
            ).strip(),
            "65a40a34f726fde557712dadba0130dd1fd8c845",
        )
        names = {
            "app_lifespan", "http_support", "http_middleware", "schemas",
            "web_routes", "auth_routes", "admin_routes", "chat_routes",
        }
        allowed = {"src/backend/chatbot/app.py"} | {
            f"src/backend/chatbot/{name}.py" for name in names
        } | {
            ".github/workflows/b71-kp-acceptance.yml",
            "tests/test_evaluation_repository_boundaries.py",
            "harness/tasks.json",
            "harness/validate.cjs",
            "harness/records/B71-APP-SPLIT-20261218.md",
            "docs/backend-module-map.md",
            "README.md",
        }

        def tracked(root):
            raw = subprocess.check_output(
                ["git", "ls-files", "-z"], cwd=root
            )
            return {os.fsdecode(p) for p in raw.split(b"\0") if p}

        combined_split_ref = os.environ.get("B71_COMBINED_SPLIT_REFERENCE")
        candidate = Path(combined_split_ref).resolve() if combined_split_ref else ROOT
        if combined_split_ref:
            self.assertEqual(
                subprocess.check_output(
                    ["git", "rev-parse", "HEAD"], cwd=candidate, text=True
                ).strip(),
                "52ea79d2b9bab476a80c9b12ecbf32db8f05b861",
            )
        candidate_backend = candidate / "src/backend/chatbot"
        before, after = tracked(old), tracked(candidate)
        self.assertFalse(before - after, "no original file may disappear")
        self.assertLessEqual(after - before, allowed)
        for path in sorted(before - allowed):
            with self.subTest(protected=path):
                self.assertEqual(
                    (old / path).read_bytes(), (candidate / path).read_bytes()
                )
        # Add a link without rewriting any existing README text.
        baseline_readme = (old / "README.md").read_text(encoding="utf-8")
        candidate_readme = (candidate / "README.md").read_text(encoding="utf-8")
        self.assertEqual(
            candidate_readme.replace(
                "\n[백엔드 파일별 역할 및 코드 지도](docs/backend-module-map.md)\n",
                "", 1
            ),
            baseline_readme,
        )
        source_root = old / "src/backend/chatbot"
        original = ast.parse(
            (source_root / "app.py").read_text(encoding="utf-8")
        )
        entries = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
        definitions = {
            node.name: ast.dump(node)
            for node in ast.walk(original)
            if isinstance(node, entries) and node.name != "create_app"
        }
        actual = {}
        constants = {}
        for name in sorted(names):
            module = ast.parse((candidate_backend / (name + ".py")).read_text())
            for node in ast.walk(module):
                if isinstance(node, entries):
                    self.assertNotIn(node.name, actual)
                    actual[node.name] = ast.dump(node)
            for node in module.body:
                if isinstance(node, ast.Assign):
                    for target in node.targets:
                        if isinstance(target, ast.Name):
                            constants[target.id] = ast.dump(node)
        for name, definition in definitions.items():
            with self.subTest(moved=name):
                self.assertEqual(actual.get(name), definition)
        self.assertEqual(len(definitions), 46)
        self.assertEqual(set(actual) - set(definitions), {
            "build_lifespan", "register_http_middleware",
            "register_web_routes", "register_auth_routes",
            "register_admin_routes", "register_chat_routes",
        })
        for node in original.body:
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        self.assertEqual(constants[target.id], ast.dump(node))
        composition = (candidate_backend / "app.py").read_text(encoding="utf-8")
        self.assertLessEqual(len(composition.splitlines()), 100)
        old_factory = next(
            n for n in original.body
            if isinstance(n, ast.FunctionDef) and n.name == "create_app"
        )
        new_factory = next(
            n for n in ast.parse(composition).body
            if isinstance(n, ast.FunctionDef) and n.name == "create_app"
        )
        self.assertEqual(ast.dump(old_factory.args), ast.dump(new_factory.args))
        chat = ast.parse((candidate_backend / "chat_routes.py").read_text())
        register = next(
            node for node in chat.body
            if isinstance(node, ast.FunctionDef)
            and node.name == "register_chat_routes"
        )
        expected_lock = ast.dump(ast.parse("active_users = set()").body[0])
        self.assertIn(expected_lock, [ast.dump(n) for n in register.body])
        self.assertNotIn("active_users", {
            target.id for node in chat.body if isinstance(node, ast.Assign)
            for target in node.targets if isinstance(target, ast.Name)
        })

        def contract(root):
            command = (
                "import json; from pathlib import Path; "
                "from chatbot.app import create_app; "
                "from chatbot.settings import Settings; "
                "from chatbot.store import SCHEMA; "
                "a=create_app(Settings(Path('unused.db'))); "
                "print(json.dumps({'api':a.openapi(),'schema':SCHEMA,"
                "'routes': [(r.path,sorted(r.methods or []),r.name,"
                "r.include_in_schema) for r in a.routes]},sort_keys=True))"
            )
            return json.loads(subprocess.check_output(
                [sys.executable, "-c", command], cwd=root, text=True
            ))

        self.assertEqual(contract(old), contract(candidate))

    def test_combined_candidate_preserves_both_pinned_feature_trees(self):
        """Verify exact approved union, preserving each reviewed feature."""
        split = os.environ.get("B71_COMBINED_SPLIT_REFERENCE")
        search = os.environ.get("B71_COMBINED_ADMIN_REFERENCE")
        if not (split and search):
            self.skipTest("combined candidate needs both exact CI checkouts")
        split, search = Path(split), Path(search)
        for root, sha in (
            (split, "52ea79d2b9bab476a80c9b12ecbf32db8f05b861"),
            (search, "17533feafece1c4e4e1ea9c17691d56dcf4695d7"),
        ):
            self.assertEqual(
                subprocess.check_output(
                    ["git", "rev-parse", "HEAD"], cwd=root, text=True
                ).strip(), sha,
            )

        def tracked(root):
            raw = subprocess.check_output(["git", "ls-files", "-z"], cwd=root)
            return {os.fsdecode(p) for p in raw.split(b"\0") if p}

        # When the SQL editor is added later, run this original exact union
        # check on the immutable PR52 candidate instead of weakening it.
        reference = os.environ.get("B71_SQL_COMBINED_REFERENCE")
        historical_root = Path(reference).resolve() if reference else ROOT
        if reference:
            self.assertEqual(subprocess.check_output(
                ["git", "rev-parse", "HEAD"], cwd=historical_root, text=True
            ).strip(), "f5966d5254085dab23ec183dce68fac58c3c66a5")

        split_files, search_files = tracked(split), tracked(search)
        changed = {
            ".github/workflows/b71-kp-acceptance.yml",
            "harness/tasks.json",
            "harness/validate.cjs",
            "harness/records/B71-COMBINED-20261218.md",
            "docs/backend-module-map.md",
            "src/backend/chatbot/app.py",
            "src/backend/chatbot/http_middleware.py",
            "tests/test_evaluation_repository_boundaries.py",
        }
        # Existing protected files remain byte-identical to the split candidate.
        # All exclusive search files are taken from the original search commit.
        record = "harness/records/B71-COMBINED-20261218.md"
        self.assertEqual(tracked(historical_root), split_files | search_files | {record})
        for path in sorted(split_files - changed - {
            "src/frontend/chat.html",
        }):
            self.assertEqual(
                (historical_root / path).read_bytes(), (split / path).read_bytes(), path,
            )
        for path in sorted((search_files - split_files) | {
            "src/frontend/chat.html",
        }):
            self.assertEqual(
                (historical_root / path).read_bytes(), (search / path).read_bytes(), path,
            )
        # The only composition change is the approved module import/registration.
        backend = "src/backend/chatbot/"
        app_old = (split / (backend + "app.py")).read_text(encoding="utf-8")
        app_expected = app_old.replace(
            "from .admin_routes import register_admin_routes\n",
            "from .admin_routes import register_admin_routes\n"
            "from .admin_search import register_admin_search\n", 1,
        ).replace(
            "    register_admin_overview(app, path, settings, session_token, error)\n",
            "    register_admin_overview(app, path, settings, session_token, error)\n"
            "    register_admin_search(app, path, settings, session_token, error)\n", 1,
        )
        self.assertEqual(
            (historical_root / (backend + "app.py")).read_text(encoding="utf-8"),
            app_expected,
        )
        # Keep PR50's read-only search requests from refreshing the idle session.
        mw_old = (split / (backend + "http_middleware.py")).read_text(encoding="utf-8")
        mw_expected = mw_old.replace(
            "                        if request.headers.get('x-b71-activity') == '1':\n",
            "                        if (\n"
            "                            request.headers.get('x-b71-activity') == '1'\n"
            "                            and request.url.path.rstrip('/') not in {\n"
            "                                '/api/admin/data-search',\n"
            "                                '/api/admin/data-search/page',\n"
            "                            }\n"
            "                        ):\n", 1,
        )
        self.assertEqual(
            (historical_root / (backend + "http_middleware.py")).read_text(encoding="utf-8"),
            mw_expected,
        )

        def contract(root):
            command = (
                "import json; from pathlib import Path; "
                "from chatbot.app import create_app; "
                "from chatbot.settings import Settings; "
                "from chatbot.store import SCHEMA; "
                "a=create_app(Settings(Path('unused.db'))); "
                "print(json.dumps({'api':a.openapi(),'schema':SCHEMA,"
                "'routes': [(r.path,sorted(r.methods or []),r.name,"
                "r.include_in_schema) for r in a.routes]},sort_keys=True))"
            )
            return json.loads(subprocess.check_output(
                [sys.executable, "-c", command], cwd=root, text=True,
            ))

        combined, original_split, original_search = (
            contract(historical_root), contract(split), contract(search)
        )
        self.assertEqual(combined["api"], original_split["api"])
        self.assertEqual(combined["schema"], original_split["schema"])
        self.assertEqual(combined, original_search)
        self.assertEqual(
            [route for route in combined["routes"]
             if route not in original_split["routes"]],
            [route for route in original_search["routes"]
             if route not in original_split["routes"]],
        )
        self.assertEqual(
            [route for route in combined["routes"]
             if route in original_split["routes"]],
            original_split["routes"],
        )
        # Preserve the original approved ledger rows (not just their IDs).
        def tasks(root):
            data = json.loads((root / "harness/tasks.json").read_text())
            return {task["id"]: task for task in data["tasks"]}

        final = tasks(historical_root)
        for prior in (tasks(split), tasks(search)):
            for key, value in prior.items():
                self.assertEqual(final[key], value, key)

    def test_sql_editor_integration_preserves_exact_candidates(self):
        """Compare the exact PR52 and PR53 union, not a relaxed allowlist."""
        combined_ref = os.environ.get("B71_SQL_COMBINED_REFERENCE")
        editor_ref = os.environ.get("B71_SQL_EDITOR_REFERENCE")
        if not (combined_ref and editor_ref):
            self.skipTest("SQL editor integration needs exact CI checkouts")
        combined, editor = Path(combined_ref), Path(editor_ref)
        for root, sha in (
            (combined, "f5966d5254085dab23ec183dce68fac58c3c66a5"),
            (editor, "2f1ec621e8f160acd8bbd28f322d26fe5e495ffc"),
        ):
            self.assertEqual(subprocess.check_output(
                ["git", "rev-parse", "HEAD"], cwd=root, text=True
            ).strip(), sha)

        def tracked(root):
            raw = subprocess.check_output(["git", "ls-files", "-z"], cwd=root)
            return {os.fsdecode(p) for p in raw.split(b"\0") if p}

        old, other = tracked(combined), tracked(editor)
        record = "harness/records/B71-COMBINED-SQL-20261218.md"
        self.assertEqual(tracked(ROOT), old | other | {record})
        # Every file of the previous integrated tree stays byte-identical
        # except this exact set needed to reconcile the two approved features.
        allowed = {
            ".github/workflows/b71-kp-acceptance.yml",
            "docs/backend-module-map.md",
            "harness/tasks.json", "harness/validate.cjs",
            "src/backend/chatbot/app.py",
            "src/backend/chatbot/http_middleware.py",
            "src/backend/chatbot/admin_search.py",
            "tests/test_evaluation_repository_boundaries.py",
        }
        for path in sorted(old - allowed):
            self.assertEqual((ROOT / path).read_bytes(),
                             (combined / path).read_bytes(), path)
        for path in sorted((other - old) | {
            "src/backend/chatbot/admin_search.py",
        }):
            self.assertEqual((ROOT / path).read_bytes(),
                             (editor / path).read_bytes(), path)

        backend = "src/backend/chatbot/"
        app_before = (combined / (backend + "app.py")).read_text()
        app_expected = app_before.replace(
            "from .admin_search import register_admin_search\n",
            "from .admin_search import register_admin_search\n"
            "from .admin_sql import register_admin_sql\n", 1,
        ).replace(
            "    register_admin_search(app, path, settings, session_token, error)\n",
            "    register_admin_search(app, path, settings, session_token, error)\n"
            "    register_admin_sql(app, path, settings, session_token, error)\n", 1,
        )
        self.assertEqual((ROOT / (backend + "app.py")).read_text(), app_expected)
        middleware = combined / (backend + "http_middleware.py")
        expected = middleware.read_text().replace(
            "                                '/api/admin/data-search/page',\n",
            "                                '/api/admin/data-search/page',\n"
            "                                '/api/admin/data-search/editor',\n"
            "                                '/api/admin/data-search/sql',\n", 1,
        )
        self.assertEqual((ROOT / (backend + "http_middleware.py")).read_text(), expected)
        # Existing ledger rows are immutable and all approved paths retained.
        def ledger(root):
            return json.loads((root / "harness/tasks.json").read_text())
        final = ledger(ROOT)
        rows = {row["id"]: row for row in final["tasks"]}
        for prior in (ledger(combined), ledger(editor)):
            self.assertLessEqual(set(prior["approved_write_paths"]),
                                 set(final["approved_write_paths"]))
            for task in prior["tasks"]:
                self.assertEqual(rows[task["id"]], task)
        def contract(root):
            command = (
                "import json; from pathlib import Path; "
                "from chatbot.app import create_app; "
                "from chatbot.settings import Settings; "
                "from chatbot.store import SCHEMA; "
                "a=create_app(Settings(Path('unused.db'))); "
                "print(json.dumps({'api':a.openapi(),'schema':SCHEMA,"
                "'routes': [(r.path,sorted(r.methods or []),r.name,"
                "r.include_in_schema) for r in a.routes]},sort_keys=True))"
            )
            return json.loads(subprocess.check_output(
                [sys.executable, "-c", command], cwd=root, text=True
            ))
        result, before, expected = contract(ROOT), contract(combined), contract(editor)
        self.assertEqual(result, expected)
        self.assertEqual(result["api"], before["api"])
        self.assertEqual(result["schema"], before["schema"])
        self.assertEqual([r for r in result["routes"] if r in before["routes"]],
                         before["routes"])
        self.assertEqual(len(result["routes"]) - len(before["routes"]), 4)


if __name__ == "__main__":
    unittest.main()

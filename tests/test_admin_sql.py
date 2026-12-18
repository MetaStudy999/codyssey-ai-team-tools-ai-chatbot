"""Security and behavior tests for the SQL editor using only synthetic data."""

import hashlib
import sqlite3
import unittest

import test_admin_search

from chatbot.admin_sql import TABLES, editor_authorizer
from chatbot.browser_sessions import csrf_value
from chatbot.store import connect


class AdminSqlTests(unittest.TestCase):
    """Use the existing independent temporary search fixture."""

    def setUp(self):
        test_admin_search.AdminSearchTests.setUp(self)
        self.editor = self.url + "/editor"
        self.query = self.url + "/sql"
        with connect(self.path) as db:
            db.execute("INSERT INTO credentials VALUES (1,?,?,600000)",
                       (b"private-salt", b"private-secret-digest"))

    def execute(self, sql, role="super_admin", **kwargs):
        return self.client.post(
            self.query, json={"sql": sql}, headers=self.headers[role], **kwargs
        )

    def digest(self):
        return hashlib.sha256(self.path.read_bytes()).hexdigest()

    def test_select_join_group_cte_and_alias(self):
        before = self.digest()
        for sql, expected in (
            ("SELECT id,name FROM stores", [[1, "<script>fixture</script>"]]),
            ("SELECT COUNT(*) AS member_count FROM users", [[6]]),
            ("SELECT s.id, a.role FROM stores s JOIN member_accounts a "
             "ON s.owner_user_id=a.user_id", [[1, "store_owner"]]),
            ("WITH c AS (SELECT kind,COUNT(*) AS n FROM store_requests "
             "GROUP BY kind) SELECT kind,n FROM c ORDER BY kind",
             [["order", 1], ["reservation", 1]]),
            ("-- allowed comment\nSELECT id FROM stores;", [[1]]),
            ("SELECT date(created_at,'+9 hours') AS date_kst, COUNT(*) FROM chats "
             "GROUP BY date_kst", [["2026-12-18", 1]]),
        ):
            with self.subTest(sql=sql):
                response = self.execute(sql)
                self.assertEqual(response.status_code, 200, response.text)
                self.assertEqual(response.json()["rows"], expected)
                self.assertEqual(response.headers["cache-control"], "no-store")
        self.assertEqual(self.digest(), before)

    def test_sensitive_tables_and_columns_denied_even_indirectly(self):
        before = self.digest()
        blocked = (
            "SELECT * FROM credentials",
            "SELECT count(*) FROM credentials",
            "SELECT * FROM sessions",
            "SELECT token_hash AS harmless FROM sessions",
            "SELECT name FROM users",
            "SELECT question FROM chats",
            "SELECT count(question) FROM chats",
            "SELECT payload FROM store_requests",
            "SELECT snapshot FROM store_requests",
            "SELECT display_name FROM member_accounts",
            "SELECT reason FROM member_audit",
            "SELECT previous FROM member_audit",
            "SELECT current FROM member_audit",
            "SELECT value FROM member_settings",
            "SELECT token_hash FROM browser_sessions",
            "SELECT sql FROM sqlite_master",
            "SELECT name FROM pragma_table_info('credentials')",
            "SELECT (SELECT digest FROM credentials LIMIT 1)",
            "WITH c AS (SELECT token_hash FROM sessions) SELECT * FROM c",
            "SELECT id FROM users WHERE EXISTS (SELECT 1 FROM credentials)",
            "SELECT id FROM users ORDER BY (SELECT digest FROM credentials)",
            "SELECT id FROM users UNION ALL SELECT user_id FROM credentials",
        )
        for sql in blocked:
            with self.subTest(sql=sql):
                res = self.execute(sql)
                self.assertEqual(res.status_code, 400, res.text)
                self.assertNotIn("private-", res.text)
        self.assertEqual(self.digest(), before)

    def test_writes_multiple_statements_and_extensions_denied(self):
        before = self.digest()
        for sql in (
            "INSERT INTO users(name) VALUES ('changed')",
            "UPDATE stores SET name='changed'",
            "DELETE FROM stores",
            "DROP TABLE stores",
            "CREATE TEMP TABLE x(id)",
            "PRAGMA query_only=OFF",
            "ATTACH DATABASE ':memory:' AS other",
            "VACUUM",
            "SELECT id FROM stores; DELETE FROM stores",
            "SELECT id FROM stores; SELECT id FROM users",
            "WITH x AS (SELECT 1) DELETE FROM stores",
            "/* allowed-looking */ UPDATE stores SET name='changed'",
            "SELECT load_extension('unapproved')",
            "SELECT randomblob(1000000)",
            "SELECT printf('%10000000s','x')",
            "WITH RECURSIVE x(n) AS (SELECT 1 UNION ALL SELECT n+1 FROM x) SELECT n FROM x",
        ):
            with self.subTest(sql=sql):
                self.assertEqual(self.execute(sql).status_code, 400)
        self.assertEqual(self.digest(), before)
        self.assertEqual(editor_authorizer(sqlite3.SQLITE_DELETE, "stores", None,
                                           "main", None), sqlite3.SQLITE_DENY)
        self.assertEqual(editor_authorizer(sqlite3.SQLITE_READ, "sessions",
                                           "token_hash", "main", None), sqlite3.SQLITE_DENY)

    def test_super_admin_only_and_editor_link(self):
        self.assertEqual(self.client.get(self.editor).status_code, 401)
        self.assertEqual(self.client.post(self.query, json={"sql":"SELECT 1"}).status_code, 401)
        for role in ("system_admin", "customer", "store_owner", "pending", "expired"):
            with self.subTest(role=role):
                expected = 401 if role == "expired" else 403
                self.assertEqual(self.client.get(self.editor, headers=self.headers[role]).status_code, expected)
                self.assertEqual(self.execute("SELECT 1", role=role).status_code, expected)
        for role, visible in (("super_admin", True), ("system_admin", False)):
            page = self.client.get(self.url + "/page", headers=self.headers[role])
            self.assertEqual("SQL 직접 입력 편집기" in page.text, visible)
        page = self.client.get(self.editor, headers=self.admin)
        self.assertIn('id="sql-input"', page.text)
        self.assertIn("조회 가능한 테이블·필드", page.text)
        self.assertNotIn("token_hash", page.text)
        self.assertNotIn("credentials", page.text)
        self.assertIn("/admin-sql-editor.js", page.text)
        for route in ("/admin-sql-editor.js", "/admin-sql-editor.css"):
            self.assertEqual(self.client.get(route).status_code, 200)
        script = self.client.get("/admin-sql-editor.js").text
        self.assertIn("textContent", script)
        self.assertNotIn("innerHTML", script)

    def test_cookie_csrf_and_no_session_renewal(self):
        token = self.tokens["super_admin"]
        headers = {"Cookie": "b71_session=" + token, "Origin": "http://testserver"}
        before = self.digest()
        self.assertEqual(self.client.get(self.editor, headers=headers).status_code, 200)
        self.assertEqual(self.client.post(self.query, json={"sql":"SELECT 1"}, headers=headers).status_code, 403)
        headers["X-B71-CSRF"] = csrf_value(token)
        headers["Origin"] = "https://wrong.example"
        self.assertEqual(self.client.post(self.query, json={"sql":"SELECT 1"}, headers=headers).status_code, 403)
        headers["Origin"] = "http://testserver"
        headers["X-B71-Activity"] = "1"
        res = self.client.post(self.query, json={"sql":"SELECT 1"}, headers=headers)
        self.assertEqual(res.status_code, 200, res.text)
        self.assertEqual(self.digest(), before)

    def test_result_limits_and_invalid_request(self):
        with connect(self.path) as db:
            db.executemany("INSERT INTO users(name) VALUES (?)", [(f"fixture-{i}",) for i in range(125)])
        res = self.execute("SELECT id FROM users ORDER BY id").json()
        self.assertEqual(res["row_count"], 100)
        self.assertTrue(res["truncated"])
        self.assertFalse(self.execute("SELECT id FROM users LIMIT 1").json()["truncated"])
        clipped = self.execute("SELECT '" + "a"*600 + "' AS value").json()
        self.assertTrue(clipped["cells_clipped"])
        self.assertEqual(len(clipped["rows"][0][0]), 501)
        self.assertEqual(self.execute("SELECT 1e999").json()["rows"], [["inf"]])
        self.assertEqual(self.execute("SELECT 'x'; " + " " * 8200).status_code, 400)
        self.assertEqual(self.client.post(self.query, json={"sql":"SELECT 1","extra":"x"},
                                          headers=self.admin).status_code, 400)
        self.assertEqual(self.client.post(self.query, json={"sql":"SELECT 1"},
                                          params={"sql":"SELECT 1"}, headers=self.admin).status_code, 400)
        self.assertEqual(self.client.post(self.query, content=b"x"*17000,
                                          headers={**self.admin,"Content-Type":"application/json"}).status_code, 400)

    def test_all_presets_supported_and_schema_fields_exist(self):
        for preset in test_admin_search.PRESETS.values():
            with self.subTest(preset=preset.title):
                response = self.execute(preset.sql)
                self.assertEqual(response.status_code, 200, response.text)
        for table, (_, columns) in TABLES.items():
            with self.subTest(table=table):
                response = self.execute(f"SELECT {','.join(columns)} FROM {table} LIMIT 1")
                self.assertEqual(response.status_code, 200, response.text)

    def test_expensive_query_bounded(self):
        # Many allowed rows; the Cartesian product must not monopolize SQLite.
        with connect(self.path) as db:
            db.executemany("INSERT INTO users(name) VALUES (?)",
                           [(f"big-fixture-{i}",) for i in range(320)])
        res = self.execute(
            "SELECT SUM(a.id*b.id*c.id*d.id) FROM users a CROSS JOIN users b "
            "CROSS JOIN users c CROSS JOIN users d"
        )
        self.assertEqual(res.status_code, 408, res.text)


if __name__ == "__main__":
    unittest.main()

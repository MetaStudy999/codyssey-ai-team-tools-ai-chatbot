"""제품 API 경로·파라미터와 DB 스키마의 호환성을 보호하는 회귀 시험."""
import hashlib
import sqlite3
import tempfile
import unittest
from pathlib import Path

from chatbot.app import create_app
from chatbot.settings import Settings
from chatbot.store import SCHEMA

# 기준 제품 0b4b8f21: 공개 API 경로, HTTP 메서드, 파라미터 위치·이름·필수 여부.
EXPECTED_ROUTES = {'/': {'get': []},
 '/api/admin/api-catalog': {'get': [('header', 'authorization', False)]},
 '/api/admin/claim': {'post': [('header', 'authorization', False)]},
 '/api/admin/limit': {'post': [('header', 'authorization', False)]},
 '/api/admin/overview': {'get': [('header', 'authorization', False)]},
 '/api/admin/stores': {'get': [('header', 'authorization', False), ('query', 'after', False)],
                       'post': [('header', 'authorization', False)]},
 '/api/admin/users': {'get': [('header', 'authorization', False), ('query', 'after', False)]},
 '/api/admin/users/{target}/approval': {'post': [('header', 'authorization', False),
                                                 ('path', 'target', True)]},
 '/api/auth/login': {'post': []},
 '/api/auth/logout': {'post': [('header', 'authorization', False)]},
 '/api/auth/register': {'post': []},
 '/api/auth/registration-options': {'get': [('query', 'after', False)]},
 '/api/auth/session': {'get': [('header', 'authorization', False)],
                       'post': [('header', 'authorization', False)]},
 '/api/chat': {'post': [('header', 'authorization', False)]},
 '/api/me': {'get': [('header', 'authorization', False)]},
 '/api/me/chats': {'get': [('header', 'authorization', False), ('query', 'store_id', False)]},
 '/api/me/member-profile': {'put': [('header', 'authorization', False)]},
 '/api/me/membership': {'get': [('header', 'authorization', False)]},
 '/api/me/role-request': {'post': [('header', 'authorization', False)]},
 '/api/me/store-requests': {'get': [('header', 'authorization', False), ('query', 'sid', True)]},
 '/api/me/store-requests/{rid}/cancel': {'post': [('header', 'authorization', False),
                                                  ('path', 'rid', True)]},
 '/api/member-requests/{rid}/decision': {'post': [('header', 'authorization', False),
                                                  ('path', 'rid', True)]},
 '/api/members': {'get': [('header', 'authorization', False),
                          ('query', 'after', False),
                          ('query', 'q', False),
                          ('query', 'role', False),
                          ('query', 'status', False)]},
 '/api/members/{uid}': {'patch': [('header', 'authorization', False), ('path', 'uid', True)]},
 '/api/members/{uid}/audit': {'get': [('header', 'authorization', False), ('path', 'uid', True)]},
 '/api/owner/activity': {'get': [('header', 'authorization', False)]},
 '/api/owner/catalog': {'get': [('header', 'authorization', False)],
                        'put': [('header', 'authorization', False)]},
 '/api/owner/requests': {'get': [('header', 'authorization', False)]},
 '/api/owner/requests/{rid}': {'put': [('header', 'authorization', False), ('path', 'rid', True)]},
 '/api/owner/store': {'get': [('header', 'authorization', False)],
                      'put': [('header', 'authorization', False)]},
 '/api/stores': {'get': [('header', 'authorization', False), ('query', 'after', False)]},
 '/api/stores/{sid}/catalog': {'get': [('header', 'authorization', False), ('path', 'sid', True)]},
 '/api/stores/{sid}/requests': {'post': [('header', 'authorization', False),
                                         ('path', 'sid', True)]},
 '/healthz': {'get': []},
 '/readyz': {'get': []}}

class BackendReadabilityContractTests(unittest.TestCase):
    def test_schema_unchanged(self):
        self.assertEqual(hashlib.sha256(SCHEMA.encode()).hexdigest(),
                         "e0c0f399c84001011a8e0dc2a923c7ff922c46b28790de50d1db908dfe44f4db")
        with sqlite3.connect(":memory:") as db:
            db.executescript(SCHEMA)
            tables = db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'").fetchall()
            self.assertEqual(len(tables), 18)

    def test_public_route_and_parameter_contract(self):
        with tempfile.TemporaryDirectory() as folder:
            app = create_app(Settings(db_path=Path(folder) / "contract.db"))
            paths = app.openapi()["paths"]
        actual = {
            path: {
                method: sorted((p["in"], p["name"], p.get("required", False))
                               for p in entry.get("parameters", []))
                for method, entry in methods.items()
            }
            for path, methods in paths.items()
        }
        self.assertEqual(actual, EXPECTED_ROUTES)

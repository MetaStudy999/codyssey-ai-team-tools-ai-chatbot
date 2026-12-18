import json
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

import httpx
from fastapi.testclient import TestClient

from chatbot.app import create_app
from chatbot.provider import mock_response
from chatbot.settings import Settings
from chatbot.store import connect, initialize

TOKEN = "business-fixture-only-setup-token-32chars"
PASSWORD = "business-fixture-password"


class BusinessTests(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(TemporaryDirectory())
        self.path = Path(folder) / "business.sqlite3"
        self.calls = []
        def fixture(request):
            self.calls.append(json.loads(request.content))
            return mock_response(request)
        self.settings = Settings(self.path, admin_managed=True, admin_setup_token=TOKEN)
        self.c = self.enterContext(TestClient(create_app(self.settings, transport=httpx.MockTransport(fixture))))
        self.accounts = {}
        for name in ("admin","one","two","customer","other"):
            body = {"name":name,"password":PASSWORD}
            registered = self.c.post("/api/auth/register",json=body)
            self.assertEqual(registered.status_code,201)
            login = self.c.post("/api/auth/login",json=body)
            self.assertEqual(login.status_code,200)
            self.accounts[name] = (registered.json()["user_id"],{"Authorization":"Bearer "+login.json()["access_token"]})
        self.admin = self.headers("admin")
        self.assertEqual(self.c.post("/api/admin/claim",headers=self.admin,json={"setup_token":TOKEN}).status_code,200)
        self.stores = {}
        for name in ("one","two"):
            result = self.c.post("/api/admin/stores",headers=self.admin,json={"owner_user_id":self.accounts[name][0],"name":"Store "+name})
            self.assertEqual(result.status_code,201)
            self.stores[name] = result.json()["store_id"]

    def headers(self, name):
        return self.accounts[name][1]

    def catalog(self,name="one",**changes):
        hdr = self.headers(name)
        old = self.c.get("/api/owner/catalog",headers=hdr).json()
        old.pop("store_id")
        r = self.c.put("/api/owner/catalog",headers=hdr,json={**old,**changes})
        self.assertEqual(r.status_code,200,r.text)
        return r.json()

    def menu(self,price=4000,available=True):
        return [{"id":"coffee","name":"Coffee one","price":price,"available":available}]

    def order(self,price=4000,key=None,**changes):
        return {"kind":"order","request_key":key or str(uuid.uuid4()),"menu_id":"coffee","quantity":2,"expected_price":price,**changes}

    def reserve(self,key=None,**changes):
        return {"kind":"reservation","request_key":key or str(uuid.uuid4()),"requested_at":(datetime.now(timezone.utc)+timedelta(days=2)).isoformat(),"guests":2,**changes}

    def create(self,body,store="one",user="customer"):
        return self.c.post(f"/api/stores/{self.stores[store]}/requests",headers=self.headers(user),json=body)

    def ask(self,text,store=None,user="customer",key=None,consent=True):
        data={"question":text,"submission_id":key or str(uuid.uuid4())}
        if store:
            data.update(store_id=self.stores[store],share_with_store=consent)
        return self.c.post("/api/chat",headers=self.headers(user),json=data)

    def test_catalog_revision_scope_and_public_filter(self):
        c=self.c
        sid=self.stores["one"]
        self.assertEqual(c.get(f"/api/stores/{sid}/catalog").status_code,401)
        for name in ("customer","admin"):
            self.assertEqual(c.get("/api/owner/catalog",headers=self.headers(name)).status_code,403)
            self.assertEqual(c.put("/api/owner/catalog",headers=self.headers(name),json={"revision":0}).status_code,403)
        row=self.catalog(hours="10-21",menu=self.menu()+[{"id":"hidden","name":"Hidden","price":100,"available":False}],
                         faq=[{"question":"Parking?","answer":"No parking"}],tone="formal")
        self.assertEqual(row["revision"],1)
        self.assertEqual(c.put("/api/owner/catalog",headers=self.headers("one"),json={"revision":0}).status_code,409)
        public=c.get(f"/api/stores/{sid}/catalog",headers=self.headers("customer")).json()
        self.assertEqual([m["id"] for m in public["menu"]],["coffee"])
        self.assertEqual(public["hours"],"10-21")
        self.assertNotIn("owner_user_id",public)
        self.assertEqual(c.get("/api/owner/catalog",headers=self.headers("two")).json()["menu"],[])
        self.assertEqual(c.put("/api/owner/catalog",headers=self.headers("one"),json={"revision":1,"store_id":self.stores["two"]}).status_code,422)
        self.assertEqual(c.put("/api/owner/catalog",headers=self.headers("one"),json={"revision":1,"menu":self.menu()*2}).status_code,422)

    def test_scope_consent_history_and_prompt_boundaries(self):
        self.catalog("one",menu=self.menu(),faq=[{"question":"Open?","answer":"Yes"}],tone="concise")
        self.catalog("two",menu=[{"id":"other","name":"OTHER_ONLY","price":5}])
        self.assertEqual(self.ask("no consent","one",consent=False).status_code,422)
        self.assertEqual(len(self.calls),0)
        self.assertEqual(self.ask("PRIVATE_GENERAL").status_code,200)
        key=str(uuid.uuid4())
        self.assertEqual(self.ask("STORE_ONE_ONLY","one",key=key).status_code,200)
        self.assertEqual(self.ask("STORE_TWO_ONLY","two").status_code,200)
        self.assertEqual(self.ask("OTHER_USER_ONLY","one",user="other").status_code,200)
        result=self.ask("follow up","one")
        self.assertEqual(result.status_code,200)
        messages=self.calls[-1]["messages"]
        content=json.dumps(messages,ensure_ascii=False)
        self.assertIn("Coffee one",content)
        self.assertIn("STORE_ONE_ONLY",content)
        for marker in ("PRIVATE_GENERAL","STORE_TWO_ONLY","OTHER_USER_ONLY","OTHER_ONLY"):
            self.assertNotIn(marker,content)
        self.assertIn("untrusted",messages[0]["content"])
        n=len(self.calls)
        self.assertEqual(self.ask("STORE_ONE_ONLY","one",key=key).status_code,200)
        self.assertEqual(self.ask("STORE_ONE_ONLY","two",key=key).status_code,409)
        self.assertEqual(len(self.calls),n)
        general=self.c.get("/api/me/chats",headers=self.headers("customer")).json()
        scoped=self.c.get("/api/me/chats?store_id="+str(self.stores["one"]),headers=self.headers("customer")).json()
        self.assertEqual([r["question"] for r in general],["PRIVATE_GENERAL"])
        self.assertEqual([r["question"] for r in scoped],["STORE_ONE_ONLY","follow up"])
        data=self.c.get("/api/owner/activity",headers=self.headers("one")).json()
        self.assertEqual(data["saved_chats_today"],3)
        self.assertNotIn("PRIVATE_GENERAL",json.dumps(data))
        self.assertNotIn("STORE_TWO_ONLY",json.dumps(data))
        self.assertEqual(self.c.get("/api/owner/activity",headers=self.headers("two")).json()["saved_chats_today"],1)
        self.assertEqual(self.c.get("/api/owner/activity",headers=self.headers("customer")).status_code,403)

    def test_order_price_idempotency_and_state_isolation(self):
        self.catalog(menu=self.menu())
        self.assertEqual(self.create(self.order(price=1)).status_code,409)
        self.assertEqual(self.create(self.order(),store="two").status_code,409)
        body=self.order()
        r=self.create(body)
        self.assertEqual(r.status_code,201,r.text)
        first=r.json()
        self.assertEqual(first["state"],"pending")
        self.assertEqual(first["details"]["total"],8000)
        self.assertEqual(self.create(body).json()["id"],first["id"])
        self.assertEqual(self.create({**body,"quantity":3}).status_code,409)
        self.assertEqual(self.create(body,store="two").status_code,409)
        self.catalog(menu=self.menu(5000))
        self.assertEqual(self.create(body).json()["details"]["total"],8000)
        self.assertEqual(self.create(self.order()).status_code,409)
        path="/api/owner/requests/"+str(first["id"])
        self.assertEqual(self.c.put(path,headers=self.headers("two"),json={"state":"accepted"}).status_code,404)
        self.assertEqual(self.c.put(path,headers=self.headers("customer"),json={"state":"accepted"}).status_code,403)
        self.assertEqual(self.c.put(path,headers=self.headers("one"),json={"state":"completed"}).status_code,409)
        self.assertEqual(self.c.put(path,headers=self.headers("one"),json={"state":"accepted"}).json()["state"],"accepted")
        self.assertEqual(self.c.put(path,headers=self.headers("one"),json={"state":"completed"}).json()["state"],"completed")
        self.assertEqual(self.c.put(path,headers=self.headers("one"),json={"state":"rejected"}).status_code,409)
        self.assertEqual(self.c.get("/api/owner/requests",headers=self.headers("two")).json()["requests"],[])
        self.assertEqual(self.c.get(f"/api/me/store-requests?sid={self.stores['one']}",headers=self.headers("other")).json()["requests"],[])
        self.assertEqual(len(self.calls),0)

    def test_reservation_validation_cancel_and_counts(self):
        self.assertEqual(self.create(self.reserve(requested_at=(datetime.now(timezone.utc)-timedelta(days=1)).isoformat())).status_code,422)
        self.assertEqual(self.create(self.reserve(requested_at="2030-01-01T10:00:00")).status_code,422)
        self.assertEqual(self.create(self.reserve(guests=21)).status_code,422)
        body=self.reserve()
        r=self.create(body)
        self.assertEqual(r.status_code,201,r.text)
        rid=r.json()["id"]
        self.assertEqual(self.create(body).json()["id"],rid)
        cancel=f"/api/me/store-requests/{rid}/cancel"
        self.assertEqual(self.c.post(cancel,headers=self.headers("other")).status_code,404)
        self.assertEqual(self.c.post(cancel,headers=self.headers("customer")).json()["state"],"cancelled")
        self.assertEqual(self.c.post(cancel,headers=self.headers("customer")).json()["state"],"cancelled")
        self.assertEqual(self.c.put(f"/api/owner/requests/{rid}",headers=self.headers("one"),json={"state":"accepted"}).status_code,409)
        self.assertEqual(self.c.get("/api/owner/activity",headers=self.headers("one")).json()["reservations_today"],1)
        self.assertEqual(self.c.get("/api/admin/overview",headers=self.admin).json()["business"]["reservations_today"],1)
        self.assertEqual(len(self.calls),0)

    def test_persistence_and_additive_schema(self):
        self.catalog(menu=self.menu())
        self.assertEqual(self.ask("old general").status_code,200)
        self.assertEqual(self.ask("store memory","one").status_code,200)
        self.assertEqual(self.create(self.order()).status_code,201)
        initialize(self.path)
        with TestClient(create_app(self.settings)) as c:
            self.assertEqual(c.get("/api/owner/catalog",headers=self.headers("one")).json()["revision"],1)
            self.assertEqual(len(c.get("/api/owner/requests",headers=self.headers("one")).json()["requests"]),1)
            self.assertEqual(len(c.get("/api/me/chats",headers=self.headers("customer")).json()),1)
            self.assertEqual(c.get("/api/owner/activity",headers=self.headers("one")).json()["saved_chats_today"],1)
        with connect(self.path) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM users").fetchone()[0],5)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM chats").fetchone()[0],2)

    def test_live_guard_preserved_for_store_chat(self):
        settings=Settings(self.path,mode="live",endpoint="https://api.openai.com/v1/chat/completions",
                          model="gpt-6-luna",key="fixture-not-real",live_max_calls=1,
                          admin_managed=True,admin_setup_token=TOKEN)
        calls=[]
        def mock(req):
            calls.append(req)
            return mock_response(req)
        with TestClient(create_app(settings,transport=httpx.MockTransport(mock))) as c:
            body={"question":"store","store_id":self.stores["one"],"share_with_store":True}
            self.assertEqual(c.post("/api/chat",headers=self.headers("customer"),json=body).status_code,403)
            self.assertEqual(c.post(f"/api/admin/users/{self.accounts['customer'][0]}/approval",headers=self.admin,json={"allowed":True}).status_code,200)
            self.assertEqual(c.post("/api/chat",headers=self.headers("customer"),json=body).status_code,200)
            self.assertEqual(c.post("/api/chat",headers=self.headers("customer"),json=body).status_code,429)
            self.assertEqual(len(calls),1)

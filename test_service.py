"""Exercise the real HTTP API with an isolated database and an ephemeral port."""
import sys
import tempfile
import threading
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import server
import json
from functools import partial
from urllib.request import Request,urlopen
from urllib.error import HTTPError

class Service(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(dir=Path.cwd())
        self.addCleanup(self.temp.cleanup)
        server.DB=Path(self.temp.name)/"test.db"
        server.initialize()
        self.http=server.ThreadingHTTPServer(("127.0.0.1",0),partial(server.Handler,directory=str(server.PUBLIC)))
        self.base="http://127.0.0.1:"+str(self.http.server_port)
        server.ORIGIN=self.base
        threading.Thread(target=self.http.serve_forever,daemon=True).start()
        self.addCleanup(self.http.server_close)
        self.addCleanup(self.http.shutdown)
    def call(self,path,body=None,origin=None):
        req=Request(self.base+"/api/"+path,data=json.dumps(body).encode() if body is not None else None,headers={"Origin":origin or self.base,"Content-Type":"application/json"})
        try:
            with urlopen(req) as r:return r.status,json.load(r)
        except HTTPError as e:
            with e:return e.code,json.load(e)
    def test_profile(self):
        item=next(iter(server.KNOWN))
        payload={"items":[item],"consent":True}
        for bad in [dict(payload,extra="reject"),dict(payload,consent=False),dict(payload,items=["invalid"])]:
            self.assertEqual(self.call("profiles",bad)[0],400)
        self.assertEqual(self.call("profiles",payload,"https://example.org")[0],403)
        status,data=self.call("profiles",payload)
        self.assertEqual(status,201)
        path="profiles/"+data["id"]
        self.assertEqual(self.call(path),(200,{"items":[item],"version":1}))
        self.assertEqual(self.call("remove",dict(data,key="incorrect"))[0],403)
        self.assertEqual(self.call("remove",data)[0],200)
        self.assertEqual(self.call(path)[0],404)
    def test_concurrent_persistence_and_failure(self):
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=4) as pool:
            statuses=list(pool.map(lambda _:self.call("reviews",{"topic":"Catalog","stars":3})[0],range(12)))
        self.assertEqual(statuses,[201]*12)
        server.initialize()
        self.assertEqual(self.call("reviews")[1],{"ratings":[["Catalog",3,12]]})
        server.DB=Path(self.temp.name)/"missing-directory"/"unavailable.sqlite"
        self.assertEqual(self.call("reviews")[0],503)
    def test_feedback(self):
        self.assertEqual(self.call("reviews")[1],{"ratings":[]})
        self.assertEqual(self.call("reviews",{"topic":"Catalog","stars":0})[0],400)
        self.assertEqual(self.call("reviews",{"topic":"Tools","stars":4})[0],201)
        self.assertEqual(self.call("reviews")[1],{"ratings":[["Tools",4,1]]})
        with server.database() as db:db.execute("UPDATE quota SET writes=500")
        self.assertEqual(self.call("reviews",{"topic":"Tools","stars":4})[0],429)
if __name__=="__main__":unittest.main()

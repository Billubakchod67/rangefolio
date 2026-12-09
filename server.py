"""Single-instance Rangefolio origin. Place behind HTTPS for public use."""
from contextlib import contextmanager
import hashlib
import hmac
import json
import os
import re
import secrets
import sqlite3
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from time import time
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
PUBLIC = ROOT/"public"
DB = Path(os.environ.get("RF_DB",ROOT/"private"/"community.sqlite"))
ORIGIN = os.environ.get("SITE_ORIGIN","http://127.0.0.1:8766").rstrip("/")
KNOWN = {s["id"] for s in json.loads((PUBLIC/"catalog.json").read_text(encoding="utf8"))}
TAGS = ("Catalog","Tools","Accessibility","Account integration")

@contextmanager
def database():
    db = sqlite3.connect(DB, timeout=3)
    db.execute("PRAGMA secure_delete=ON")
    try:
        with db:
            yield db
    finally:
        db.close()

def initialize():
    DB.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    with database() as db:
        db.executescript("""CREATE TABLE IF NOT EXISTS profiles(id TEXT PRIMARY KEY, digest TEXT NOT NULL, items TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS reviews(topic TEXT, stars INTEGER, count INTEGER, PRIMARY KEY(topic,stars));
        CREATE TABLE IF NOT EXISTS quota(day INTEGER PRIMARY KEY, writes INTEGER);""")

class Handler(SimpleHTTPRequestHandler):
    timeout = 12
    def log_message(self,*args):
        pass
    def end_headers(self):
        for line in (ROOT/"_headers").read_text().splitlines()[1:]:
            name,value=line.strip().split(": ",1)
            self.send_header(name,value)
        if self.path.startswith("/api/"):
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Robots-Tag","noindex, nofollow")
        super().end_headers()
    def list_directory(self,path):
        self.send_error(404)
    def reply(self,status,value):
        data=json.dumps(value).encode()
        self.send_response(status)
        self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        if not self.path.startswith("/api/"):
            return super().do_GET()
        try:
            with database() as db:
                if self.path=="/api/reviews":
                    rows=db.execute("SELECT topic,stars,count FROM reviews ORDER BY topic,stars").fetchall()
                    return self.reply(200,{"ratings":rows})
                if re.fullmatch(r"/api/profiles/[a-zA-Z0-9_-]{22}",self.path):
                    row=db.execute("SELECT items FROM profiles WHERE id=?",(self.path.split("/")[-1],)).fetchone()
                    if row:return self.reply(200,{"version":1,"items":json.loads(row[0])})
                return self.reply(404,{"error":"Unavailable"})
        except sqlite3.Error:
            return self.reply(503,{"error":"Database unavailable"})
    def do_POST(self):
        if self.headers.get("Origin")!=ORIGIN or self.headers.get_content_type()!="application/json":
            return self.reply(403,{"error":"Same-origin JSON required"})
        try:
            size=int(self.headers.get("Content-Length","0"))
            if not 0<size<=10000: raise ValueError()
            body=json.loads(self.rfile.read(size))
            if not isinstance(body,dict): raise ValueError()
            with database() as db:
                db.execute("BEGIN IMMEDIATE")
                if self.path=="/api/remove":
                    if set(body)!={"id","key"} or not all(isinstance(v,str) and len(v)<=100 for v in body.values()):raise ValueError()
                    digest=hashlib.sha256(body["key"].encode()).hexdigest()
                    row=db.execute("SELECT digest FROM profiles WHERE id=?",(body["id"],)).fetchone()
                    if not row or not hmac.compare_digest(row[0],digest):return self.reply(403,{"error":"Invalid management key"})
                    db.execute("DELETE FROM profiles WHERE id=?",(body["id"],))
                    db.commit()
                    return self.reply(200,{"deleted":True})
                if self.path not in ("/api/reviews","/api/profiles"):return self.reply(404,{"error":"Unavailable"})
                day=int(time()//86400)
                db.execute("DELETE FROM quota WHERE day<>?",(day,))
                db.execute("INSERT OR IGNORE INTO quota VALUES(?,0)",(day,))
                if db.execute("SELECT writes FROM quota WHERE day=?",(day,)).fetchone()[0]>=500:
                    return self.reply(429,{"error":"Daily capacity reached"})
                if self.path=="/api/reviews":
                    if set(body)!={"topic","stars"} or body["topic"] not in TAGS or type(body["stars"])!=int or not 1<=body["stars"]<=5:raise ValueError()
                    db.execute("INSERT INTO reviews VALUES(?,?,1) ON CONFLICT(topic,stars) DO UPDATE SET count=count+1",(body["topic"],body["stars"]))
                    result={"recorded":True}
                else:
                    ids=body.get("items")
                    if set(body)!={"items","consent"} or body["consent"] is not True or not isinstance(ids,list) or not 1<=len(ids)<=100 or not all(isinstance(i,str) and i in KNOWN for i in ids):raise ValueError()
                    key=secrets.token_urlsafe(32)
                    uid=secrets.token_urlsafe(16)
                    db.execute("INSERT INTO profiles VALUES(?,?,?)",(uid,hashlib.sha256(key.encode()).hexdigest(),json.dumps(list(dict.fromkeys(ids)))))
                    result={"id":uid,"key":key}
                db.execute("UPDATE quota SET writes=writes+1 WHERE day=?",(day,))
                db.commit()
                return self.reply(201,result)
        except (ValueError,TypeError,RecursionError):
            return self.reply(400,{"error":"Invalid request"})
        except sqlite3.Error:
            return self.reply(503,{"error":"Database unavailable"})

if __name__=="__main__":
    os.umask(0o077)
    initialize()
    ThreadingHTTPServer(("127.0.0.1",int(os.environ.get("PORT","8766"))),partial(Handler,directory=str(PUBLIC))).serve_forever()

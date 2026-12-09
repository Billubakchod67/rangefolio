"""Rebuild an extracted public distribution with a synthetic HTTPS origin."""
import json
import os
from html.parser import HTMLParser
from pathlib import Path
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile

root=Path(__file__).resolve().parent
class Tags(HTMLParser):
    def handle_starttag(self,tag,attrs):
        self.tags.append((tag,dict(attrs)))
def inspect(path):
    parser=Tags()
    parser.tags=[]
    parser.feed(path.read_text(encoding="utf8"))
    return parser.tags
with tempfile.TemporaryDirectory(dir=root) as folder:
    work=Path(folder)
    with zipfile.ZipFile(root/"public/source.zip") as archive:
        archive.extractall(work)
    env=dict(os.environ,SITE_ORIGIN="https://rangefolio.example",GOOGLE_SITE_VERIFICATION="test-google",BING_SITE_VERIFICATION="test-bing",RIOT_SITE_VERIFICATION="riot-test-value")
    subprocess.run([sys.executable,"build.py"],cwd=work,env=env,check=True)
    site=work/"public"
    assert (site/"riot.txt").read_bytes() == b"riot-test-value"
    with zipfile.ZipFile(site/"source.zip") as archive:
        assert "riot.txt" not in archive.namelist()
    urls={node.text for node in ET.parse(site/"sitemap.xml").iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")}
    assert len(urls)==len(list(site.rglob("index.html")))-4
    for slug in ("profile","showcase","dashboard","404"):
        assert not any(u.endswith("/"+slug+"/") for u in urls)
        assert ("meta",{"name":"robots","content":"noindex"}) in inspect(site/slug/"index.html")
    head=inspect(site/"index.html")
    assert ("link",{"rel":"canonical","href":"https://rangefolio.example/"}) in head
    assert ("meta",{"name":"google-site-verification","content":"test-google"}) in head
    assert ("meta",{"name":"msvalidate.01","content":"test-bing"}) in head
    assert ("meta",{"property":"og:image","content":"https://rangefolio.example/social.png"}) in head
    records=json.loads((site/"catalog.json").read_text(encoding="utf8"))
    assert any(row["price"]==1775 and row["video"] for row in records)
    env.pop("RIOT_SITE_VERIFICATION")
    subprocess.run([sys.executable,"build.py"],cwd=work,env=env,check=True)
    assert not (site/"riot.txt").exists()
    print(f"Clean source rebuild passed; {len(urls)} public sitemap records; private indexing and ownership metadata verified.")

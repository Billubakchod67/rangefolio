from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
import zipfile
site = Path(__file__).resolve().parent / "public"
class Audit(HTMLParser):
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "h1":
            self.headings += 1
        if tag == "img":
            assert attrs.get("alt") and urlsplit(attrs["src"]).hostname == "media.valorant-api.com"
        for key in ("src", "href"):
            url = attrs.get(key, "")
            if url.startswith("/"):
                assert (site / url.lstrip("/")).exists(), url
for file in site.rglob("*.html"):
    parser = Audit()
    parser.headings = 0
    parser.feed(file.read_text(encoding="utf8"))
    assert parser.headings == 1, file
assert "<input" not in (site/"connect/index.html").read_text(encoding="utf8")
with zipfile.ZipFile(site/"source.zip") as archive:
    assert {"LICENSE","build.py","data/weapons.json"} <= set(archive.namelist())
    assert archive.testzip() is None
print("Passed static page, link, image, account form and source archive checks.")

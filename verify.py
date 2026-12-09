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
            assert "alt" in attrs and (urlsplit(attrs["src"]).hostname == "media.valorant-api.com" or attrs["src"].startswith(("/thumbs/","/design/")))
        for key in ("src", "href"):
            url = attrs.get(key, "")
            if url.startswith("/"):
                assert (site / urlsplit(url).path.lstrip("/")).exists(), url
google_verification = site.parent / "verification" / "google3469819445fd45e9.html"
assert (site / google_verification.name).read_bytes() == google_verification.read_bytes()
for file in site.rglob("*.html"):
    if file == site / google_verification.name:
        continue
    parser = Audit()
    parser.headings = 0
    parser.feed(file.read_text(encoding="utf8"))
    assert parser.headings == 1, file
assert 'type="password"' not in (site/"connect/index.html").read_text(encoding="utf8")
with zipfile.ZipFile(site/"source.zip") as archive:
    assert {"LICENSE","build.py","data/weapons.json"} <= set(archive.namelist())
    for entry in archive.namelist():
        parts=Path(entry).parts
        assert not any(part in ("private","tools","node_modules",".git","__pycache__") for part in parts)
        assert not entry.endswith((".sqlite",".db",".pem",".exe",".env")) and not entry.startswith("/")
        data=archive.read(entry)
        assert not any(mark in data for mark in (b"-----BEGIN "+b"PRIVATE KEY-----",b"-----BEGIN "+b"RSA PRIVATE KEY-----"))
    assert archive.testzip() is None
print("Passed static page, link, image, account form and source archive checks.")

"""Extract actual titled patch articles from Riot's public news index."""
import json
import re
import subprocess
from html.parser import HTMLParser
from pathlib import Path

class Index(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = {}
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        path = a.get("href","")
        if tag != "a" or not re.fullmatch(r"/en-us/news/game-updates/valorant-patch-notes-[0-9-]+/?", path):
            return
        for value in a.values():
            match = re.search(r"patch notes (\d+)\.(\d+)",value or "",re.I)
            if match:
                self.links[tuple(map(int,match.groups()))] = path
                break

if __name__ == "__main__":
    html = subprocess.check_output(["curl","-fsSL","--max-time","30","https://playvalorant.com/en-us/news/tags/patch-notes/"])
    index = Index()
    index.feed(html.decode())
    if not index.links:
        raise SystemExit("No titled patch links found; keeping previous archive.")
    records=[{"version":f"{a}.{b:02d}","path":index.links[a,b]} for a,b in sorted(index.links,reverse=True)]
    dest=Path(__file__).resolve().parent/"data/patches.json"
    temp=dest.with_suffix(".tmp")
    temp.write_text(json.dumps({"data":records}),encoding="utf8")
    temp.replace(dest)

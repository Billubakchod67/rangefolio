"""Refresh a verified public game-data generation in a disposable CI checkout."""
from pathlib import Path
import json
import subprocess
import tempfile

ROOT=Path(__file__).resolve().parent
ENDPOINTS={"buddies":"buddies","weapons":"weapons","agents":"agents?isPlayableCharacter=true","maps":"maps","bundles":"bundles","contenttiers":"contenttiers","competitivetiers":"competitivetiers"}
def get(name):
    raw=subprocess.check_output(["curl","--retry","2","--max-time","45","-fsSL","https://valorant-api.com/v1/"+name])
    result=json.loads(raw)
    if result["status"]!=200 or not result["data"]:raise ValueError("Empty upstream response")
    return raw,result["data"]
def main():
    version,info=get("version")
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        stage=Path(temp)
        for name,endpoint in ENDPOINTS.items():
            raw,rows=get(endpoint)
            ids={r["uuid"] for r in rows if r.get("tiers") or r.get("displayName")}
            if not ids or len(ids)!=len(rows):raise ValueError("Unexpected records in "+name)
            (stage/(name+".json")).write_bytes(raw)
        if get("version")[1]["manifestId"]!=info["manifestId"]:raise ValueError("Patch changed during refresh")
        (stage/"version.json").write_bytes(version)
        for file in stage.iterdir():file.replace(ROOT/"data"/file.name)
if __name__=="__main__":main()

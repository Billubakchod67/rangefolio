"""Cache regional bulletins from the public feed used by Riot's status website."""
import concurrent.futures
import json
from datetime import datetime,timezone
from pathlib import Path
import subprocess
root=Path(__file__).resolve().parent
def region(code):
    url="https://valorant.secure.dyn.riotcdn.net/channels/public/x/status/"+code+".json"
    try:
        record=json.loads(subprocess.check_output(["curl","-fsSL","--max-time","12",url]))
        notices=[]
        for key in ("incidents","maintenances"):
            for item in record[key]:
                title=next((x["content"] for x in item["titles"] if x["locale"]=="en_US"),"Untitled notice")
                notices.append(title)
        return {"region":record["name"],"notices":notices,"url":url}
    except (OSError,ValueError,KeyError,subprocess.SubprocessError):
        return {"region":code.upper(),"notices":None,"url":url}
if __name__=="__main__":
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        rows=list(pool.map(region,("na","eu","ap","br","kr","latam")))
    path=root/"data/status.json"
    if not any(r["notices"] is not None for r in rows): raise SystemExit("All regions unavailable; preserving previous snapshot")
    temp=path.with_suffix(".tmp")
    temp.write_text(json.dumps({"data":{"checked":datetime.now(timezone.utc).isoformat(timespec="minutes"),"regions":rows}}),encoding="utf8")
    temp.replace(path)

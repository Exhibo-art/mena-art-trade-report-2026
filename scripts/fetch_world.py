"""World totals: every reporting country, partner = World, HS chapter 97 and heading 9701, 2015 to 2025.

One file per year and flow in raw/world/. Public preview endpoint, no key.
Existing files are not downloaded again.
"""
from pathlib import Path
ROOT_DIR = str(Path(__file__).resolve().parent.parent)      # the project folder (the parent of scripts/)
import json, time, urllib.request, os
OUT = ROOT_DIR+"/raw/world"; os.makedirs(OUT, exist_ok=True)
for y in range(2015,2026):
    for f in "MX":
        p = f"{OUT}/WORLD_{y}_{f}.json"
        if os.path.exists(p): continue
        url = f"https://comtradeapi.un.org/public/v1/preview/C/A/HS?period={y}&partnerCode=0&flowCode={f}&cmdCode=97,9701&partner2Code=0&customsCode=C00&motCode=0&includeDesc=true"
        for attempt in range(6):
            try:
                b = urllib.request.urlopen(url,timeout=90).read(); d = json.loads(b); assert "data" in d
                open(p,"wb").write(b); print(y,f,d["count"],flush=True); time.sleep(2.5); break
            except Exception as e: time.sleep(15*(attempt+1))

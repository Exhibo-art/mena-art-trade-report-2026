"""Monthly UN Comtrade data for 2026 reported by the 15 countries themselves, HS chapter 97.

Step 1 saves UN Comtrade's catalogue of published monthly datasets (raw/availability/da_<month>.json).
Step 2 downloads imports and exports for every month that one of the 15 countries has published
(raw/monthly_2026/). Public preview endpoint, no key. Existing files are not downloaded again.
"""
from pathlib import Path
ROOT_DIR = str(Path(__file__).resolve().parent.parent)      # the project folder (the parent of scripts/)
import json, time, urllib.request, urllib.parse, os
BASE = "https://comtradeapi.un.org/public/v1/preview/C/M/HS"
CATALOGUE = "https://comtradeapi.un.org/public/v1/getDA/C/M/HS?period="
ISO = {784:"ARE",682:"SAU",634:"QAT",414:"KWT",48:"BHR",512:"OMN",818:"EGY",504:"MAR",788:"TUN",400:"JOR",422:"LBN",760:"SYR",368:"IRQ",364:"IRN",792:"TUR"}
CMDS = ["97","9701","9702","9703","9706"]
MONTHS = [f"2026{m:02d}" for m in range(1,11)]      # January to October 2026
AV = ROOT_DIR+"/raw/availability"; OUT = ROOT_DIR+"/raw/monthly_2026"
for folder in (AV, OUT): os.makedirs(folder, exist_ok=True)
log = open(ROOT_DIR+"/raw/calls_log.tsv","a")

def fetch(url):
    for attempt in range(6):
        try:
            body = urllib.request.urlopen(url,timeout=90).read(); d = json.loads(body)
            if "data" not in d: raise Exception(str(d)[:200])
            return body, d
        except Exception as e: print("retry",attempt,url,e,flush=True); time.sleep(15*(attempt+1))
    return None, None

# Step 1: which of the 15 countries have published which months
published = {}
for m in MONTHS:
    path = f"{AV}/da_{m}.json"
    if not os.path.exists(path):
        body, d = fetch(CATALOGUE+m)
        if body is None: continue
        open(path,"wb").write(body); time.sleep(2.5)
    for r in json.load(open(path))["data"]:
        if r["reporterCode"] in ISO: published.setdefault(r["reporterCode"], []).append(m)

# Step 2: the data
def get(q,path):
    if os.path.exists(path): return json.load(open(path))["count"]
    q = dict(partner2Code=0,customsCode="C00",motCode=0,includeDesc="true",**q)
    url = BASE+"?"+urllib.parse.urlencode(q,safe=",")
    body, d = fetch(url)
    if body is None:
        log.write(f"FAIL\t{url}\t-\t{path}\n"); log.flush(); return -1
    open(path,"wb").write(body)
    log.write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())}\t{url}\t{d['count']}\t{os.path.basename(path)}\n"); log.flush(); time.sleep(2.5); return d["count"]

for c,months in published.items():
    for p in months:
        for f in "MX":
            q = {"reporterCode":c,"period":p,"flowCode":f,"cmdCode":",".join(CMDS)}
            if get(q,f"{OUT}/{ISO[c]}_{p}_{f}_all.json")>=500:
                for cm in CMDS: q["cmdCode"]=cm; get(q,f"{OUT}/{ISO[c]}_{p}_{f}_{cm}.json")
print("done",flush=True)

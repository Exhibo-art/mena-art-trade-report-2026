"""Annual UN Comtrade data for the 15 countries, HS chapter 97, 2015 to 2025.

Two sets of files are saved, one JSON file per country, year and flow:
  raw/direct/  what each of the 15 countries reported itself (imports and exports by partner)
  raw/mirror/  what all other countries reported about it (their exports to it and imports from it)

Uses the public preview endpoint, which needs no key and returns at most 500 records per call.
When a call reaches that limit, the same request is repeated for each product code separately.
Files that already exist are not downloaded again, so the script can be restarted.
"""
from pathlib import Path
ROOT_DIR = str(Path(__file__).resolve().parent.parent)      # the project folder (the parent of scripts/)
import json, time, urllib.request, urllib.parse, os
BASE = "https://comtradeapi.un.org/public/v1/preview/C/A/HS"
COUNTRIES = {784:"ARE",682:"SAU",634:"QAT",414:"KWT",48:"BHR",512:"OMN",818:"EGY",504:"MAR",788:"TUN",400:"JOR",422:"LBN",760:"SYR",368:"IRQ",364:"IRN",792:"TUR"}
CMDS = ["97","9701","9702","9703","9706"]
OUT = ROOT_DIR+"/raw"
for sub in ("direct","mirror"): os.makedirs(f"{OUT}/{sub}", exist_ok=True)
log = open(OUT+"/calls_log.tsv","a")      # time, address, number of records, file

def get(params, path):
    if os.path.exists(path): return json.load(open(path)).get("count",0)
    q = dict(partner2Code=0,customsCode="C00",motCode=0,includeDesc="true"); q.update(params)
    url = BASE+"?"+urllib.parse.urlencode(q,safe=",")
    for attempt in range(6):
        try:
            with urllib.request.urlopen(url,timeout=90) as r: body=r.read()
            d = json.loads(body)
            if "data" not in d: raise Exception(str(d)[:200])
            open(path,"wb").write(body)        # the response is saved unchanged
            log.write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())}\t{url}\t{d['count']}\t{os.path.basename(path)}\n"); log.flush()
            time.sleep(2.5); return d["count"]
        except Exception as e:
            print("retry",attempt,url,e,flush=True); time.sleep(15*(attempt+1))
    log.write(f"FAIL\t{url}\t-\t{path}\n"); log.flush(); return -1

for mode in ["direct","mirror"]:
  for code,iso in COUNTRIES.items():
    for y in range(2015,2026):
      for f in ["M","X"]:
        key = "reporterCode" if mode=="direct" else "partnerCode"
        p = {key:code,"period":y,"flowCode":f,"cmdCode":",".join(CMDS)}
        n = get(p,f"{OUT}/{mode}/{iso}_{y}_{f}_all.json")
        if n>=500:                                # limit reached: one call per product code
            for c in CMDS:
                p["cmdCode"]=c; get(p,f"{OUT}/{mode}/{iso}_{y}_{f}_{c}.json")
print("done",flush=True)

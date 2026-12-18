"""Data for the comparisons behind the gap index.

  raw/reexport/       all flows with the world, HS chapter 97, for the 15 countries and 16 comparison countries
  raw/control_art/    art (97, 9701) of the 16 comparison countries, by partner, own and partner records
  raw/control_goods/  four other goods of the 15 countries: jewellery 7113, watches 9102, cars 8703, medicines 3004

Public preview endpoint, no key. Existing files are not downloaded again, so the script can be restarted.
"""
from pathlib import Path
ROOT_DIR = str(Path(__file__).resolve().parent.parent)      # the project folder (the parent of scripts/)
import json, time, urllib.request, urllib.parse, os
R = ROOT_DIR+"/raw/"
THE_15 = [784,682,634,414,48,512,818,504,788,400,422,760,368,364,792]
COMPARISON = [842,826,251,757,276,380,724,528,56,40,344,702,156,392,410,699]
for sub in ("reexport","control_art","control_goods"): os.makedirs(R+sub, exist_ok=True)
LOG = open(R+"controls_calls_log.tsv","a")

def get(path, **q):
    if os.path.exists(path): return json.load(open(path))["count"]
    q.setdefault("motCode",0); q.setdefault("customsCode","C00"); q.setdefault("partner2Code",0); q.setdefault("includeDesc","true")
    url = "https://comtradeapi.un.org/public/v1/preview/C/A/HS?"+urllib.parse.urlencode(q,safe=",")
    for attempt in range(7):
        try:
            b = urllib.request.urlopen(url,timeout=90).read(); d = json.loads(b); assert "data" in d, str(d)[:150]
            open(path,"wb").write(b); LOG.write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())}\t{url}\t{d['count']}\t{os.path.basename(path)}\n"); LOG.flush(); time.sleep(2.3); return d["count"]
        except Exception as e: time.sleep(12*(attempt+1))
    LOG.write(f"FAIL\t{url}\n"); LOG.flush(); return -1

def both(folder, c, y, cmds):
    # own records (the country is the reporter) and partner records (the country is the partner)
    for mode,key in [("direct","reporterCode"),("mirror","partnerCode")]:
        for f in "MX":
            base = f"{R}{folder}/{mode}_{c}_{y}_{f}"
            n = get(base+"_all.json", **{key:c,"period":y,"flowCode":f,"cmdCode":",".join(cmds)})
            if n>=500:                            # limit of 500 records reached: one call per product code
                for cm in cmds: get(f"{base}_{cm}.json", **{key:c,"period":y,"flowCode":f,"cmdCode":cm})

# 1. re-exports: all flows with the world, chapter 97
for c in THE_15+COMPARISON:
    for y in [2019,2023]:
        get(f"{R}reexport/{c}_{y}.json", reporterCode=c, period=y, partnerCode=0, cmdCode="97")
# 2. art of the comparison countries
for y in [2023,2019,2021,2017,2015,2024]:
    for c in COMPARISON: both("control_art",c,y,["97","9701"])
# 3. other goods of the 15 countries
for y in [2023,2019,2021]:
    for c in THE_15: both("control_goods",c,y,["7113","9102","8703","3004"])
print("done")

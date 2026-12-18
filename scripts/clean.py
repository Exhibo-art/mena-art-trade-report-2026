"""Builds the cleaned file art_trade_mena_clean.csv from the saved UN Comtrade responses.

Reads raw/direct/, raw/mirror/ and raw/monthly_2026/. Where a request was split by product code,
the split files replace the combined file. One row is kept per mode, period, flow, reporter,
partner and product. Nothing is added, changed or estimated.
"""
from pathlib import Path
ROOT_DIR = str(Path(__file__).resolve().parent.parent)      # the project folder (the parent of scripts/)
import json, glob, os, csv, re
R = ROOT_DIR+"/raw"; OUT = ROOT_DIR+"/art_trade_mena_clean.csv"
F = ["mode","refYear","period","flowCode","reporterCode","reporterISO","reporterDesc","partnerCode","partnerISO","partnerDesc","cmdCode","primaryValue","cifvalue","fobvalue","netWgt","qty","qtyUnitAbbr","isReported","isAggregate","classificationCode","raw_file"]
rows = []
for mode in ["direct","mirror","monthly_2026"]:
    files = sorted(glob.glob(f"{R}/{mode}/*.json"))
    split = {re.sub(r"_(97\d*)\.json$","",f) for f in files if not f.endswith("_all.json")}
    for f in files:
        base = re.sub(r"_(all|97\d*)\.json$","",f)
        if f.endswith("_all.json") and base in split: continue
        for r in json.load(open(f,encoding="utf-8"))["data"]:
            d = {k:r.get(k) for k in F if k not in("mode","raw_file")}; d["mode"]=mode; d["raw_file"]=os.path.relpath(f,ROOT_DIR); rows.append(d)
seen = set(); out = []
for d in rows:
    k = (d["mode"],d["period"],d["flowCode"],d["reporterCode"],d["partnerCode"],d["cmdCode"])
    if k in seen: continue
    seen.add(k); out.append(d)
with open(OUT,"w",newline="",encoding="utf-8") as fp:
    w = csv.DictWriter(fp,fieldnames=F); w.writeheader(); w.writerows(out)
print(len(out),"rows")

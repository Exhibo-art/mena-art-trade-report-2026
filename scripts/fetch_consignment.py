"""Imports by country of dispatch for the four importers that publish it:
United Kingdom 826, France 251, Canada 124, Spain 724 (the second partner code, partner2Code).
Also the other side: exports of all countries to these four.

Files go to raw/consignment/. Needs a UN Comtrade key in the environment variable COMTRADE_API_KEY;
the key is never written to a file. Existing files are not downloaded again.
"""
from pathlib import Path
ROOT_DIR = str(Path(__file__).resolve().parent.parent)      # the project folder (the parent of scripts/)
import os,time,json,urllib.request,urllib.parse,datetime
KEY = os.environ['COMTRADE_API_KEY']
OUT = ROOT_DIR+'/raw/consignment/'; os.makedirs(OUT, exist_ok=True)
LOG = OUT+'calls_log.tsv'
BASE = 'https://comtradeapi.un.org/data/v1/get/C/A/HS?'

def get(name,params):
    f = OUT+name
    if os.path.exists(f): return
    url = BASE+urllib.parse.urlencode(params,safe=',')
    for attempt in range(6):
        try:
            req = urllib.request.Request(url,headers={'Ocp-Apim-Subscription-Key':KEY})
            raw = urllib.request.urlopen(req,timeout=240).read()
            d = json.loads(raw); n = len(d.get('data') or [])
            open(f,'wb').write(raw)
            open(LOG,'a').write(f"{datetime.datetime.now(datetime.timezone.utc).isoformat()}\t{name}\t{url}\t{n}\t{d.get('error','')}\n")
            print(name,n,flush=True); time.sleep(1.5); return
        except Exception as e:
            print('retry',name,e,flush=True); time.sleep(10*(attempt+1))
    open(LOG,'a').write(f"{datetime.datetime.now(datetime.timezone.utc).isoformat()}\t{name}\t{url}\tFAIL\t\n")

for y in range(2015,2025):
    for r in (826,251,124,724):
        get(f'imp_{r}_{y}.json',dict(reporterCode=r,period=y,flowCode='M',cmdCode='97,9701,9706',customsCode='C00',motCode=0,includeDesc='true'))
    get(f'mirror_exp_{y}.json',dict(period=y,partnerCode='826,251,124,724',flowCode='X,RX',cmdCode='97,9701,9706',partner2Code=0,customsCode='C00',motCode=0,includeDesc='true'))
print('done')

"""Monthly art exports (HS chapter 97) of all reporting countries to the 15 countries, 2025 and 2026.

One file per quarter in raw/monthly_partners/. Needs a UN Comtrade key in the environment
variable COMTRADE_API_KEY; the key is never written to a file. Existing files are not downloaded again.
"""
from pathlib import Path
ROOT_DIR = str(Path(__file__).resolve().parent.parent)      # the project folder (the parent of scripts/)
import os,time,json,urllib.request,urllib.parse,datetime
KEY = os.environ['COMTRADE_API_KEY']
OUT = ROOT_DIR+'/raw/monthly_partners/'; os.makedirs(OUT, exist_ok=True)
LOG = OUT+'calls_log.tsv'
BASE = 'https://comtradeapi.un.org/data/v1/get/C/M/HS?'
THE_15 = '784,682,634,414,48,512,818,504,788,400,422,760,368,364,792'

def get(name,params):
    f = OUT+name
    if os.path.exists(f): return
    url = BASE+urllib.parse.urlencode(params,safe=',')
    for attempt in range(5):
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

for y in (2025,2026):
    for quarter in range(4):
        months = [f"{y}{m:02d}" for m in range(quarter*3+1,quarter*3+4)]
        if y==2026 and quarter==3: months = months[:2]      # 2026 ends in November
        get(f'exp_to_mena_{months[0]}_{months[-1]}.json',dict(period=','.join(months),partnerCode=THE_15,flowCode='X,RX',cmdCode='97,9701,9703,9706',partner2Code=0,customsCode='C00',motCode=0,includeDesc='true'))
print('done')

"""The smaller inputs of the notebook.

With a UN Comtrade key (environment variable COMTRADE_API_KEY, never written to a file):
  raw/availability_annual/   catalogue of published annual datasets, 2015 to 2025
  raw/monthly_partners/      catalogue of published monthly datasets, 2025 and 2026
  raw/reexport_all/          the UAE's own chapter-97 totals by flow, 2015 to 2025
Without a key:
  raw/national/              Eurostat: art exports of the 27 EU member states to the 15 countries; euro to US dollar rates
  raw/fred/                  FRED: Brent oil price and the US GDP price index
  raw/worldbank/             World Bank: population and GDP
  raw/wits/                  World Bank WITS (UNCTAD TRAINS): standard import tariffs on art

Existing files are not downloaded again.
"""
from pathlib import Path
ROOT_DIR = str(Path(__file__).resolve().parent.parent)      # the project folder (the parent of scripts/)
import os, time, urllib.request, urllib.error
R = ROOT_DIR+"/raw/"
for sub in ("availability_annual","monthly_partners","reexport_all","national","fred","worldbank","wits"): os.makedirs(R+sub, exist_ok=True)

def save(path, url, key=None, keep_error=False):
    if os.path.exists(path): return
    req = urllib.request.Request(url, headers={'Ocp-Apim-Subscription-Key': key} if key else {})
    for attempt in range(5):
        try:
            body = urllib.request.urlopen(req, timeout=240).read(); break
        except urllib.error.HTTPError as e:
            if keep_error and e.code == 404: body = e.read(); break      # WITS answers 404 when it has no data for a code; the answer is kept
            print('retry', path, e, flush=True); time.sleep(10*(attempt+1))
        except Exception as e:
            print('retry', path, e, flush=True); time.sleep(10*(attempt+1))
    else:
        print('FAILED', path, flush=True); return
    open(path, 'wb').write(body); print('saved', os.path.relpath(path, ROOT_DIR), len(body), flush=True); time.sleep(1.5)

# ---- UN Comtrade (key) ----
KEY = os.environ.get('COMTRADE_API_KEY')
if KEY:
    CT = "https://comtradeapi.un.org/data/v1/"
    for y in range(2015, 2026):
        save(f"{R}availability_annual/da_{y}.json", f"{CT}getDA/C/A/HS?period={y}", KEY)
    for y in (2025, 2026):
        save(f"{R}monthly_partners/availability_{y}.json", f"{CT}getDA/C/M/HS?period=" + ",".join(f"{y}{m:02d}" for m in range(1, 13)), KEY)
    save(f"{R}reexport_all/ARE_2015_2025_flows_world.json",
         f"{CT}get/C/A/HS?reporterCode=784&period=" + ",".join(str(y) for y in range(2015, 2026)) + "&partnerCode=0&partner2Code=0&cmdCode=97&flowCode=X,RX,M,RM&customsCode=C00&motCode=0", KEY)
else:
    print('COMTRADE_API_KEY is not set: the three UN Comtrade inputs are skipped')

# ---- Eurostat ----
EU27 = "AT BE BG HR CY CZ DK EE FI FR DE GR HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE".split()
THE_15 = "AE BH EG IQ IR JO KW LB MA OM QA SA SY TN TR".split()
COMEXT = ("https://ec.europa.eu/eurostat/api/comext/dissemination/statistics/1.0/data/DS-045409?format=JSON&product=97&flow=2&indicators=VALUE_IN_EUROS"
          + "".join(f"&reporter={c}" for c in EU27) + "".join(f"&partner={c}" for c in THE_15))
save(R+"national/eurostat_exports_97_annual.json",  COMEXT + "&freq=A&sinceTimePeriod=2015")
save(R+"national/eurostat_exports_97_monthly.json", COMEXT + "&freq=M&sinceTimePeriod=2025-01")
RATES = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/{}?format=JSON&statinfo=AVG&unit=NAC&currency=USD&sinceTimePeriod={}"
save(R+"national/eurostat_eurusd_annual.json",  RATES.format("ert_bil_eur_a", "2015"))
save(R+"national/eurostat_eurusd_monthly.json", RATES.format("ert_bil_eur_m", "2025-01"))

# ---- FRED ----
for series in ("POILBREUSDA", "A191RD3A086NBEA"):      # Brent crude, annual average; US GDP price index
    save(f"{R}fred/{series}.csv", f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}")

# ---- World Bank ----
for indicator in ("SP.POP.TOTL", "NY.GDP.MKTP.CD"):                   # population; GDP in current US dollars
    save(f"{R}worldbank/{indicator}.json", f"https://api.worldbank.org/v2/country/all/indicator/{indicator}?format=json&date=2015:2025&per_page=20000")

# ---- WITS: most-favoured-nation tariff for the 15 countries, subheadings of paintings, sculpture and antiques ----
COUNTRIES = [784,682,634,414,48,512,818,504,788,400,422,760,368,364,792]
PRODUCTS = ["970110","970121","970129","970191","970199","970300","970310","970390","970600","970610","970690"]
for c in COUNTRIES:
    for p in PRODUCTS:
        save(f"{R}wits/trn_{c:03d}_{p}.xml", f"https://wits.worldbank.org/API/V1/SDMX/V21/datasource/TRN/reporter/{c:03d}/partner/000/product/{p}/year/ALL/datatype/reported", keep_error=True)
print('done')

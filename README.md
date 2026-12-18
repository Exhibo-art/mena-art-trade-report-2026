# MENA Art Trade Report 2026: data and calculations

Everything needed to check or repeat the figures in the *MENA Art Trade Report 2026* by Exhibo Research.

Report: https://exhibo.art/insights/mena-art-trade-report-2026

## What is here

| Path | Contents |
|---|---|
| `notebooks/report_numbers.ipynb` | The calculation of every figure in the report, step by step, with the results shown. Start here. |
| `tables/` | 21 summary tables behind the report's exhibits, written by the notebook (CSV) |
| `scripts/` | Programs that download the data and build the cleaned file |
| `external/` | Two small reference files typed by hand: VAT rates, and dates and sale totals from the press, each with its source |
| `DATA_LOG.md` | What was downloaded, from where and when |

## What is not here, and why

The raw UN Comtrade files and the cleaned record-level file are not included. UN Comtrade data belong to the United Nations and may not be passed on as they are. Anyone can download the same data free of charge and rebuild the file with the scripts below.

## How to repeat the calculation

You need Python 3.10 or later with `pandas`, `numpy` and `jupyter`.

1. Register on the UN Comtrade developer portal and get a free API key. Set it as an environment variable: `export COMTRADE_API_KEY=<your key>`. The scripts read the key from there and never write it to a file.
2. Download the data. Each script skips files that already exist, so it can be stopped and restarted.

| Script | What it downloads | Key needed |
|---|---|---|
| `scripts/fetch.py` | Annual records of the 15 countries and of their partners, 2015 to 2025 | no |
| `scripts/fetch2026.py` | Monthly records of the 15 countries, 2026 | no |
| `scripts/fetch_world.py` | World totals by country and year | no |
| `scripts/fetch_controls.py` | Comparison countries and comparison goods for the gap index | no |
| `scripts/fetch_monthly_partners.py` | Monthly exports of all countries to the region, 2025 and 2026 | yes |
| `scripts/fetch_consignment.py` | Imports by country of dispatch for four importers | yes |
| `scripts/fetch_other.py` | Catalogues of published datasets and UAE totals by flow (key); Eurostat, FRED, World Bank and WITS (no key) | partly |

3. Run `python scripts/clean.py`. It writes `art_trade_mena_clean.csv` in the top folder.
4. Open `notebooks/report_numbers.ipynb` and run all cells. The first cell prints whether your cleaned file is identical to the one used for the report (SHA-256 checksum of the 12 December 2026 download).

UN Comtrade revises its data and adds late reporters. If your file differs from the December 2026 download, small differences in the figures are expected, and some of the notebook's built-in checks against the published values may stop with a message.

The report's figures were produced with Python 3.13.18, pandas 3.0.5 and numpy 2.5.3.

## How to cite

Exhibo Research, *MENA Art Trade Report 2026*, December 2026. Data source: UN Comtrade.

Code and tables: https://doi.org/10.5281/zenodo.25369892

## Licence

Code (the `scripts/` folder and the notebook) is released under the MIT License, see `LICENSE`.

Text, summary tables and documentation created by Exhibo (`README.md`, `DATA_LOG.md`, `tables/`, `external/`) are released under [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). You may reuse them with credit to Exhibo and a link to the report. Figures quoted from other sources in `external/` and `tables/` (tariffs, VAT rates, event and auction data) remain subject to the terms of those sources.

The underlying UN Comtrade records are not part of this repository and are not covered by these licences. They are subject to the UN Comtrade terms of use.

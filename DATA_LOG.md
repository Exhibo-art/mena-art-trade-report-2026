# Data collection log

All data were downloaded on 12 December 2026 (UTC). UN Comtrade revises its data, so a later download can differ. The cleaned file used for the report is identified by its SHA-256 checksum:

`a54f73ab1e351e95255911eadde933dd3a7c217c7943e27996704fc13d4772a5` (59,528 rows)

Raw UN Comtrade files and the cleaned file are not part of this repository. They can be rebuilt with the scripts in `scripts/` and a free UN Comtrade key (see `README.md`).

## UN Comtrade

Scope: HS chapter 97 and headings 9701, 9702, 9703, 9706; 15 reporting countries (UN codes 784, 682, 634, 414, 48, 512, 818, 504, 788, 400, 422, 760, 368, 364, 792); 2015 to 2025 annual, 2025 and 2026 monthly.

| Folder | What it holds | Endpoint | Files |
|---|---|---|---|
| `raw/direct/` | Imports and exports reported by the 15 countries, by partner | `comtradeapi.un.org/public/v1/preview/C/A/HS` | 330 |
| `raw/mirror/` | Exports to the 15 countries reported by all partners (flow X) | same | 330 |
| `raw/monthly_2026/` | Monthly records of the 15 countries, 2026 | `.../preview/C/M/HS` | 50 |
| `raw/monthly_partners/` | Monthly exports of partner countries to the region, 2025 and 2026 | `comtradeapi.un.org/data/v1/get/C/M/HS` (key) | 11 |
| `raw/world/` | World totals by year | `.../preview/C/A/HS` | 22 |
| `raw/reexport/`, `raw/reexport_all/` | Re-exports and the UAE's own totals by flow | `.../preview/C/A/HS` | 63 |
| `raw/control_art/`, `raw/control_goods/` | Comparison countries and comparison goods for the gap index | `.../preview/C/A/HS` | 636 |
| `raw/consignment/` | Breakdown by country of consignment | `.../data/v1/get/C/A/HS` (key) | 227 |
| `raw/availability/`, `raw/availability_annual/` | Catalogue of published datasets (which country has reported which year) | `comtradeapi.un.org/public/v1/getDA/C/M/HS`; `.../data/v1/getDA/C/A/HS` (key) | 22 |

Logged calls with record counts:

| Batch | Time (UTC) | Calls | Records returned |
|---|---|---|---|
| Annual, 15 countries and mirror | 03:20 to 04:09 | 660 | 56,687 |
| Monthly 2026 | 04:19 to 04:23 | 50 | 2,841 |
| Comparison countries and goods | 11:36 to 12:54 | 698 | 115,225 |

Method: one HTTP GET per country, year and flow; the response is saved unchanged as JSON; `scripts/clean.py` builds the cleaned CSV from the saved files. A missing dataset is treated as missing and never as zero.

## Other sources

| Source | Series | Address | Notes |
|---|---|---|---|
| Eurostat Comext | DS-045409, product 97, exports of the 27 member states to the 15 countries, annual since 2015 and monthly since January 2025 | `ec.europa.eu/eurostat/api/comext/dissemination/statistics/1.0/data/DS-045409` | Eurostat update stamp 13 November 2026 |
| Eurostat | Euro to US dollar rates, `ert_bil_eur_a`, `ert_bil_eur_m` | `ec.europa.eu/eurostat` | annual and monthly averages |
| FRED, Federal Reserve Bank of St. Louis | Brent price `POILBREUSDA`; US GDP price index `A191RD3A086NBEA` | `fred.stlouisfed.org/graph/fredgraph.csv?id=<series>` | |
| World Bank | Population `SP.POP.TOTL`, GDP `NY.GDP.MKTP.CD` | `api.worldbank.org` | |
| World Bank WITS/TRAINS | MFN applied tariff, eleven HS subheadings of chapter 97, 15 countries | `wits.worldbank.org/API/V1/SDMX/V21/datasource/TRN/...` | Where the database holds nothing for a code (all codes for Iraq; HS 2022 codes where the last tariff year is before 2022) the answer says so and is kept |
| PwC Worldwide Tax Summaries | Standard VAT rates | typed by hand into `external/vat_standard_rates.csv` | Iran and Syria not listed; Iraq has no single rate |
| Press and institutional pages | Dates and sale totals used as context | listed with addresses in `external/context_sources.csv` | |

## Known problems

- The UAE has not published 2024 or 2025; several other countries report with gaps. The report therefore relies on partner records (mirror data).
- Three large flows are not confirmed by the receiving country's own records: Switzerland to Qatar 2022, Saudi Arabia to Kuwait 2023, Oman to Kuwait 2024. They are shown separately everywhere.
- Monthly 2026 data cover January to August and 61 reporting countries; France and Singapore had not published enough months.
- Tariff years differ by country (2023 for most; 2020 for Lebanon, Iran and Syria; 2019 for Egypt; 2016 for Tunisia).

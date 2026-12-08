# Data

The pre-analysis plan was deposited on Zenodo on 5 December 2026 (doi:10.5281/zenodo.24853134)
before any file below was downloaded. Every file is listed in `raw/download_log.csv` with its URL, the
time of download, its size, its SHA-256 checksum and its license; the checksums are also in
`DATA_SHA256SUMS.txt`. `code/00_download.py` downloads them again.

| File | Source | Downloaded | Committed |
|---|---|---|---|
| `raw/fao/Aquaculture_2026.1.0.zip` | FAO, Global aquaculture production 2026.1.0 (1950-2024) | 5 Dec 2026 | yes |
| `raw/fao/Capture_2026.1.0.zip` | FAO, Global capture production 2026.1.0 (1950-2024) | 5 Dec 2026 | yes |
| `raw/ram/RAMLDB_v4.66.zip` | RAM Legacy Stock Assessment Database v4.66, doi:10.5281/zenodo.14043031 | 5 Dec 2026 | no (112 MB) |
| `raw/stecf/stecf_25-07_data.zip` | STECF 25-07, 2025 Annual Economic Report on the EU fishing fleet, data | 5 Dec 2026 | no (420 MB) |
| `raw/fiskeridir/driftsresultater-fartoygrupper-<year>.xls(x)` | Fiskeridirektoratet, profitability survey of the fishing fleet, tables by vessel group, 2009-2025 (17 files) | 8 Dec 2026 | yes |

Files over 50 MB are not committed, because GitHub refuses files over 100 MB; copies go to the Zenodo
data record.

Data under a non-commercial license are not used in figures.

| Series | Source | License |
|---|---|---|
| Farmed and capture production, value of farmed output, by species | FAO, FishStatJ | CC BY 4.0 |
| Price and cost per kg of farmed salmon, Norway | Fiskeridirektoratet, profitability survey of salmon and rainbow trout | to verify |
| Costs, landings, prices and days at sea by fleet segment, EU | STECF, Annual Economic Report on the EU fishing fleet | CC BY 4.0 (Commission Decision 2011/833/EU) |
| Costs and earnings of the fishing fleet, Norway | Fiskeridirektoratet, profitability survey of the fishing fleet | to verify |
| Ex-vessel prices, United States | NOAA Fisheries | to verify |
| Stock status | RAM Legacy Stock Assessment Database | CC BY 4.0 |
| Fisheries subsidies by country | Sumaila et al. (2019), Marine Policy 109:103695 | to verify |
| Fishing effort by vessel | Global Fishing Watch | CC BY-NC 4.0, numbers in the text only, not in figures |
| Fishmeal price | World Bank commodity prices | to verify |
| Consumer price index, United States | Bureau of Labor Statistics | to verify |

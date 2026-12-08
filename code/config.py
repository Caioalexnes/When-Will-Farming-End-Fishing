"""Paths, sources and the random seed of the project."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RAW = DATA / "raw"
DERIVED = DATA / "derived"
PAP = ROOT / "pap"
RESULTS = ROOT / "results"

SEED = 20261204  # fixed in the pre-analysis plan, section "Uncertainty"

# Files above this size are not committed to git (GitHub refuses files over 100 MB);
# their URL, date and SHA-256 are recorded, and copies go to the Zenodo data record.
MAX_COMMIT_BYTES = 50 * 1024 * 1024

# Every source file of stage 00: (folder under data/raw, file name, URL, license).
SOURCES = [
    ("fao", "Aquaculture_2026.1.0.zip",
     "https://www.fao.org/fishery/static/Data/Aquaculture_2026.1.0.zip",
     "CC BY 4.0 (FAO)"),
    ("fao", "Capture_2026.1.0.zip",
     "https://www.fao.org/fishery/static/Data/Capture_2026.1.0.zip",
     "CC BY 4.0 (FAO)"),
    ("ram", "RAMLDB_v4.66.zip",
     "https://zenodo.org/api/records/14043031/files/RAMLDB%20v4.66.zip/content",
     "CC BY 4.0 (doi:10.5281/zenodo.14043031)"),
    ("stecf", "stecf_25-07_data.zip",
     "https://stecf.jrc.ec.europa.eu/documents/d/stecf/stecf_25-07_data",
     "CC BY 4.0 (Commission Decision 2011/833/EU, as stated in the 2025 AER report)"),

    # Fiskeridirektoratet, profitability survey of the fishing fleet: tables by vessel group
    # (stage 01, criterion (iii); downloaded on 8 December 2026).
    ("fiskeridir", "driftsresultater-fartoygrupper-2009.xls",
     "https://www.fiskeridir.no/statistikk-tall-og-analyse/data-og-statistikk-om-yrkesfiske/lonnsomhetsundersokelsen-for-fiskeflaten/_/attachment/download/e876b898-9a09-4bec-b0af-e20a0820361d:0d8ea7add367be2118a642de58add7780dadf1bc/driftsresultater-fartoygrupper-2009-off-stat.xls",
     "NLOD 2.0 (to verify)"),
    ("fiskeridir", "driftsresultater-fartoygrupper-2010.xlsx",
     "https://www.fiskeridir.no/statistikk-tall-og-analyse/data-og-statistikk-om-yrkesfiske/lonnsomhetsundersokelsen-for-fiskeflaten/_/attachment/download/98d20774-0f4c-486b-80b5-a9c13d432920:1449ffeedc44d1979302d73d324d188f0d1bdb2f/driftsresultater-fartoygrupper-2010-off-stat.xlsx",
     "NLOD 2.0 (to verify)"),
    ("fiskeridir", "driftsresultater-fartoygrupper-2011.xlsx",
     "https://www.fiskeridir.no/statistikk-tall-og-analyse/data-og-statistikk-om-yrkesfiske/lonnsomhetsundersokelsen-for-fiskeflaten/_/attachment/download/73e6422c-39da-4224-93a8-37b6bab41755:dd11d8a35ee67dade1dd490f0805e3208c09741e/driftsresultater-fartoygrupper-2011-off-stat.xlsx",
     "NLOD 2.0 (to verify)"),
    ("fiskeridir", "driftsresultater-fartoygrupper-2012.xlsx",
     "https://www.fiskeridir.no/statistikk-tall-og-analyse/data-og-statistikk-om-yrkesfiske/lonnsomhetsundersokelsen-for-fiskeflaten/_/attachment/download/c2a4e432-75c5-478f-9806-faf6958a80ce:28f28008b81cfd54e205fde009de4575ee7a84d0/driftsresultater-fartoygrupper-2012-off-stat.xlsx",
     "NLOD 2.0 (to verify)"),
    ("fiskeridir", "driftsresultater-fartoygrupper-2013.xlsx",
     "https://www.fiskeridir.no/statistikk-tall-og-analyse/data-og-statistikk-om-yrkesfiske/lonnsomhetsundersokelsen-for-fiskeflaten/_/attachment/download/40b9a110-1243-4420-bb4f-7df80ad2e457:c6c71551a9ade48e29a50640abba45771aa6af38/driftsresultater-fartoygrupper-2013-off-stat.xlsx",
     "NLOD 2.0 (to verify)"),
    ("fiskeridir", "driftsresultater-fartoygrupper-2014.xlsx",
     "https://www.fiskeridir.no/statistikk-tall-og-analyse/data-og-statistikk-om-yrkesfiske/lonnsomhetsundersokelsen-for-fiskeflaten/_/attachment/download/07ced303-5ed8-4a00-94c6-6b4eac39dd74:f5d07f90fb4b92ce5d7f6c1f4aec06d313c969ba/driftsresultater-fartoygrupper-2014-off-stat.xlsx",
     "NLOD 2.0 (to verify)"),
    ("fiskeridir", "driftsresultater-fartoygrupper-2015.xlsx",
     "https://www.fiskeridir.no/statistikk-tall-og-analyse/data-og-statistikk-om-yrkesfiske/lonnsomhetsundersokelsen-for-fiskeflaten/_/attachment/download/57983be1-c8e6-42a6-809c-802d354ecc9d:fb0b197d8e40da6e19beb1276cb6737fca6daeb4/driftsresultater-fartoygrupper-2015-off-stat.xlsx",
     "NLOD 2.0 (to verify)"),
    ("fiskeridir", "driftsresultater-fartoygrupper-2016.xlsx",
     "https://www.fiskeridir.no/statistikk-tall-og-analyse/data-og-statistikk-om-yrkesfiske/lonnsomhetsundersokelsen-for-fiskeflaten/_/attachment/download/a02720a8-df96-448d-a162-49fef27b0c7f:3db50a840a3504369e350693ef486fc1d84012f5/driftsresultater-fartoygrupper-2016-off-stat.xlsx",
     "NLOD 2.0 (to verify)"),
    ("fiskeridir", "driftsresultater-fartoygrupper-2017.xlsx",
     "https://www.fiskeridir.no/statistikk-tall-og-analyse/data-og-statistikk-om-yrkesfiske/lonnsomhetsundersokelsen-for-fiskeflaten/_/attachment/download/e7133806-88cb-4d41-9d88-89894834498f:a233f5db3283e8a00de57c5fc3931d886853f125/driftsresultater-fartoygrupper-2017-off-stat.xlsx",
     "NLOD 2.0 (to verify)"),
    ("fiskeridir", "driftsresultater-fartoygrupper-2018.xlsx",
     "https://www.fiskeridir.no/statistikk-tall-og-analyse/data-og-statistikk-om-yrkesfiske/lonnsomhetsundersokelsen-for-fiskeflaten/_/attachment/download/fd5f3777-09b6-4abe-8fa7-2fa781dc49fa:f0cb93885e3f4dfddb5af4fa0f58fdc83a5cca1c/driftsresultater-fartoygrupper-2018-off-stat.xlsx",
     "NLOD 2.0 (to verify)"),
    ("fiskeridir", "driftsresultater-fartoygrupper-2019.xlsx",
     "https://www.fiskeridir.no/statistikk-tall-og-analyse/data-og-statistikk-om-yrkesfiske/lonnsomhetsundersokelsen-for-fiskeflaten/_/attachment/download/10637c7f-936c-4659-b7e9-7088f1810a46:e1a2aebb2d21454fe6e176653b8039a20eaf2c51/driftsresultater-fartoygrupper-2019-off-stat.xlsx",
     "NLOD 2.0 (to verify)"),
    ("fiskeridir", "driftsresultater-fartoygrupper-2020.xlsx",
     "https://www.fiskeridir.no/statistikk-tall-og-analyse/data-og-statistikk-om-yrkesfiske/lonnsomhetsundersokelsen-for-fiskeflaten/_/attachment/download/e19743f5-4015-45e5-909a-4371e22643fe:da85a245ee94f2dd6b18acbee5fde5cf99225361/driftsresultater-fartoygrupper-2020-off-stat.xlsx",
     "NLOD 2.0 (to verify)"),
    ("fiskeridir", "driftsresultater-fartoygrupper-2021.xlsx",
     "https://www.fiskeridir.no/statistikk-tall-og-analyse/data-og-statistikk-om-yrkesfiske/lonnsomhetsundersokelsen-for-fiskeflaten/_/attachment/download/770ad51d-b9d3-48e7-8ca8-d6efb8ec69cb:9a069f38d56dc8bb564127aa53d5aea3719bc77f/driftsresultater-fartoygrupper-2021-off-stat.xlsx",
     "NLOD 2.0 (to verify)"),
    ("fiskeridir", "driftsresultater-fartoygrupper-2022.xlsx",
     "https://www.fiskeridir.no/statistikk-tall-og-analyse/data-og-statistikk-om-yrkesfiske/lonnsomhetsundersokelsen-for-fiskeflaten/_/attachment/download/ced0ea79-39a6-48a2-bf49-b4dab601744d:52721f04d6fe4068022d37b5c68f77bf47236f01/driftsresultater-fartoygrupper-2022-off-stat.xlsx",
     "NLOD 2.0 (to verify)"),
    ("fiskeridir", "driftsresultater-fartoygrupper-2023.xlsx",
     "https://www.fiskeridir.no/statistikk-tall-og-analyse/data-og-statistikk-om-yrkesfiske/lonnsomhetsundersokelsen-for-fiskeflaten/_/attachment/download/b6c7b308-ab96-433f-ab85-281110c13c11:41b5405bc45a07246dde54d48897da5df7b615b4/driftsresultater-fartoygrupper-2023-off-stat.xlsx",
     "NLOD 2.0 (to verify)"),
    ("fiskeridir", "driftsresultater-fartoygrupper-2024.xlsx",
     "https://www.fiskeridir.no/statistikk-tall-og-analyse/data-og-statistikk-om-yrkesfiske/lonnsomhetsundersokelsen-for-fiskeflaten/_/attachment/download/90836805-f4bc-42f8-a10b-806589658624:1ff98d2bb55c176a923493290f5d2afcde44bb4b/driftsresultater-fartoygrupper-2024-off-stat.xlsx",
     "NLOD 2.0 (to verify)"),
    ("fiskeridir", "driftsresultater-fartoygrupper-2025.xlsx",
     "https://www.fiskeridir.no/statistikk-tall-og-analyse/data-og-statistikk-om-yrkesfiske/lonnsomhetsundersokelsen-for-fiskeflaten/_/attachment/download/52d8d982-3990-410b-a039-b78a6beb249a:7abe588a43d590894b39c677c0eef3f92a9ca29e/driftsresultater-fartoygrupper-2025-off-stat.xlsx",
     "NLOD 2.0 (to verify)"),
]

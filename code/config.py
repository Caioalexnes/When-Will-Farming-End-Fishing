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
]

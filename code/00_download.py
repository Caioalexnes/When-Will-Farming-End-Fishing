"""Stage 00: download every source file and record its URL, date and checksum.

Writes each file to data/raw/<source>/, appends a line to data/raw/download_log.csv
(file, URL, UTC time of download, bytes, SHA-256, license) and rewrites
DATA_SHA256SUMS.txt. A file already present is not downloaded again; delete it to
refresh it, and the log keeps both downloads.

Run from the repository root:  python code/00_download.py
"""

import csv
import hashlib
import sys
import urllib.request
from datetime import datetime, timezone

import config


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def download(url, dest):
    req = urllib.request.Request(url, headers={"User-Agent": "When-Will-Farming-End-Fishing/1.0"})
    tmp = dest.with_suffix(dest.suffix + ".part")
    with urllib.request.urlopen(req, timeout=600) as r, open(tmp, "wb") as f:
        while True:
            block = r.read(1 << 20)
            if not block:
                break
            f.write(block)
    tmp.rename(dest)


def main():
    log = config.RAW / "download_log.csv"
    config.RAW.mkdir(parents=True, exist_ok=True)
    new_log = not log.exists()
    with open(log, "a", newline="") as f:
        w = csv.writer(f)
        if new_log:
            w.writerow(["file", "url", "downloaded_utc", "bytes", "sha256", "license"])
        for folder, name, url, lic in config.SOURCES:
            dest = config.RAW / folder / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            if dest.exists():
                print(f"present  {dest.relative_to(config.ROOT)}")
                continue
            try:
                download(url, dest)
            except Exception as e:  # report and go on; the author downloads by hand
                print(f"FAILED   {url}: {e}", file=sys.stderr)
                continue
            when = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            w.writerow([str(dest.relative_to(config.ROOT)), url, when,
                        dest.stat().st_size, sha256(dest), lic])
            print(f"saved    {dest.relative_to(config.ROOT)}")

    # Checksums of every raw file, committed or not.
    lines = []
    for p in sorted(config.RAW.rglob("*")):
        if p.is_file() and p.name != "download_log.csv" and not p.name.endswith(".part"):
            lines.append(f"{sha256(p)}  {p.relative_to(config.ROOT).as_posix()}")
    (config.ROOT / "DATA_SHA256SUMS.txt").write_text(
        "# SHA-256 of every raw data file (sha256sum format).\n" + "\n".join(lines) + "\n")


if __name__ == "__main__":
    main()

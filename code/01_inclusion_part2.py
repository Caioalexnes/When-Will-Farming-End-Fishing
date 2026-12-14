"""Stage 01, part 2: criteria (iii) and (iv-b) for the items that pass part 1.

Follows pap/implementation_notes.md, entries of 5 December 2026 (Decisions B and D) and
8 December 2026 (Decision F). For each item that passes part 1:
  (iii)  a fleet segment (STECF) or vessel group (Fiskeridirektoratet) in which the species makes
         up at least 50% of the value of landings in at least 3 years for which the source also
         reports the segment's costs;
  (iv-b) a RAM stock of the species with B/B0 or B/Bmsy (from part 1) in an FAO major fishing
         area where that segment lands the species.
Criteria (i) and (v) are evaluated by hand for the items that pass (iii) and (iv-b).

Writes data/derived/inclusion_part2.csv and the aggregates it uses:
data/derived/stecf_shares.csv, data/derived/fiskeridir_shares.csv.
Run from the repository root:  python code/01_inclusion_part2.py
(add --reuse-stecf to read the STECF aggregates already written instead of the workbook).
"""

import io
import re
import sys
import zipfile
from collections import defaultdict

import openpyxl
import pandas as pd

import config

STECF_ZIP = config.RAW / "stecf" / "stecf_25-07_data.zip"
STECF_FS = "STECF_25 07_EU Fleet Economic and Transversal data_fleet segment level.xlsx"
LANDINGS_SHEETS = ["FS_landings FAO 2008-2012", "FS_landings FAO 2013-2017", "FS_landings FAO 2018-2023"]
COSTS = ["totcrewwage", "totunpaidlab", "totenercost", "totrepcost", "totvarcost", "totnovarcost",
         "totdepcost"]  # Decision F: the seven cost items of STECF's net profit
RAM_ZIP = config.RAW / "ram" / "RAMLDB_v4.66.zip"
RAM_XLSX = "RAMLDB v4.66/Excel/RAMLDB v4.66 (assessment data only).xlsx"
# Norwegian names of the candidate species in the vessel-group tables. Every species name in the
# 2009-2025 tables was listed and matched to the candidates: cod (Torsk), Atlantic halibut (Kveite)
# and turbot (Piggvar). Tunas appear only as a group ("Tunfisk og tunfisklignende arter"), which is
# not a species and is not assigned to one. Bluefin's own names are kept in case a table lists it.
NO_NAMES = {"COD": ["Torsk"], "HAL": ["Kveite"], "TUR": ["Piggvar"],
            "BFT": ["Makrellstørje", "Makrellstørje (tunfisk)"]}
SHARE, MIN_YEARS = 0.5, 3


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def stecf_aggregates(codes):
    """Value of landings by segment and year (all species, and each candidate by sub-region)
    and the years in which each segment reports all seven cost items."""
    z = zipfile.ZipFile(STECF_ZIP)
    wb = openpyxl.load_workbook(io.BytesIO(z.read(STECF_FS)), read_only=True)
    total = defaultdict(float)
    spec = defaultdict(float)
    for sheet in LANDINGS_SHEETS:
        for r in wb[sheet].iter_rows(min_row=2, values_only=True):
            if r[12] != "totvallandg":
                continue
            v = num(r[13])
            if v is None:
                continue
            seg = (r[2], r[9])
            total[(seg, int(r[3]))] += v
            if r[16] in codes:
                spec[(seg, int(r[3]), r[16], r[17])] += v
    costs = defaultdict(set)
    for r in wb["FS data"].iter_rows(min_row=2, values_only=True):
        if r[12] in COSTS and num(r[13]) is not None:
            costs[((r[2], r[9]), int(r[3]))].add(r[12])
    subreg = pd.DataFrame(wb["codes__regions_sub-regions"].iter_rows(values_only=True))
    wb.close()
    subreg.columns = subreg.iloc[0]
    subreg = subreg.iloc[1:][["code", "fao_major_area"]]
    rows = []
    for (seg, year, code, sr), v in spec.items():
        rows.append({"country": seg[0], "segment": seg[1], "year": year, "code": code, "sub_reg": sr,
                     "value_species": v, "value_all": total[(seg, year)],
                     "costs_reported": len(costs[(seg, year)]) == len(COSTS)})
    return pd.DataFrame(rows), subreg


def fiskeridir_shares():
    rows = []
    for p in sorted((config.RAW / "fiskeridir").glob("driftsresultater-fartoygrupper-*.xls*")):
        year = int(re.search(r"(\d{4})", p.name).group(1))
        book = pd.read_excel(p, sheet_name=None, header=None)
        for name, df in book.items():
            if "fangst" not in name.lower():
                continue
            g = re.search(r"(\d{3})", name)
            if not g:
                continue
            text = df.astype(str)
            first = text[0].str.strip()
            low = first.str.lower()
            tot = df[low.str.startswith("total") & low.str.contains("alle fiskeslag")]
            if tot.empty:
                continue
            value_all = num(tot.iloc[0, 1])
            for code, names in NO_NAMES.items():
                hit = df[low.isin([x.lower() for x in names])]
                v = num(hit.iloc[0, 1]) if not hit.empty else 0.0
                rows.append({"year": year, "group": g.group(1), "code": code,
                             "value_species": v or 0.0, "value_all": value_all})
    return pd.DataFrame(rows)


def ram_areas(stockids):
    raw = zipfile.ZipFile(RAM_ZIP).read(RAM_XLSX)
    st = pd.read_excel(io.BytesIO(raw), sheet_name="stock", engine="openpyxl")
    return st[st["stockid"].isin(stockids)][["stockid", "primary_FAOarea", "region"]]


def evaluate(cand, stocks, st, no):
    """(iii) and (iv-b) for each candidate; stocks maps a code to its admitted RAM stock ids."""
    areas = ram_areas([x for v in stocks.values() for x in v if x])
    area_of = dict(zip(areas["stockid"], areas["primary_FAOarea"].astype(str).str.extract(r"(\d+)")[0]))
    out = []
    for _, r in cand.iterrows():
        c = r["code"]
        # STECF: share by segment and year, summed over sub-regions
        s = st[st["code"] == c]
        by = s.groupby(["country", "segment", "year"]).agg(
            value_species=("value_species", "sum"), value_all=("value_all", "first"),
            costs_reported=("costs_reported", "first")).reset_index()
        by["share"] = by["value_species"] / by["value_all"]
        ok = by[(by["share"] >= SHARE) & by["costs_reported"]]
        seg_years = ok.groupby(["country", "segment"])["year"].nunique()
        segs = [k for k, n in seg_years.items() if n >= MIN_YEARS]
        # STECF writes areas as "Area 27"; RAM as "27"
        seg_area = {k: set(s[(s["country"] == k[0]) & (s["segment"] == k[1]) & (s["value_species"] > 0)]
                           ["fao_major_area"].dropna().astype(str).str.extract(r"(\d+)")[0].dropna())
                    for k in segs}
        # Fiskeridirektoratet: every published group-year reports its costs (Decision F)
        n = no[no["code"] == c].copy()
        n["share"] = n["value_species"] / n["value_all"]
        grp_years = n[n["share"] >= SHARE].groupby("group")["year"].nunique()
        groups = [g for g, k in grp_years.items() if k >= MIN_YEARS]
        iii = bool(segs or groups)
        # (iv-b): an admitted stock of the species in an area where a qualifying segment lands it
        stock_area = {x: area_of.get(x) for x in stocks[c] if x}
        match = []
        for k, ar in seg_area.items():
            match += [f"{k[0]} {k[1]} / {x} (area {a})" for x, a in stock_area.items() if a in ar]
        for g in groups:
            match += [f"NOR group {g} / {x} (area {a})" for x, a in stock_area.items() if a == "27"]
        out.append({
            "code": c, "Scientific_Name": r["Scientific_Name"], "Name_En": r["Name_En"],
            "iii": iii,
            "iii_stecf_segments": ";".join(f"{a} {b}" for a, b in segs),
            "iii_stecf_best": (f"{seg_years.idxmax()[0]} {seg_years.idxmax()[1]}: {seg_years.max()} years"
                               if len(seg_years) else ""),
            "iii_max_share_stecf": round(by["share"].max(), 3) if len(by) else 0.0,
            "iii_norway_groups": ";".join(groups),
            "iii_max_share_norway": round(n["share"].max(), 3) if len(n) else 0.0,
            "ram_stock_areas": ";".join(f"{x}:{a}" for x, a in stock_area.items()),
            "iv_b": bool(match), "iv_b_matches": ";".join(match),
        })
    res = pd.DataFrame(out)
    res["pass_part2"] = res["iii"] & res["iv_b"]
    return res


def stecf_table(codes, cache):
    if "--reuse-stecf" in sys.argv and cache.exists():  # the STECF workbook takes long to read
        return pd.read_csv(cache)
    st, subreg = stecf_aggregates(codes)
    st = st.merge(subreg, left_on="sub_reg", right_on="code", how="left", suffixes=("", "_sr")).drop(
        columns="code_sr")
    st.to_csv(cache, index=False)
    return st


def main():
    p1 = pd.read_csv(config.DERIVED / "inclusion_part1.csv")
    cand = p1[p1["pass_part1"]].copy()
    st = stecf_table(set(cand["code"]), config.DERIVED / "stecf_shares.csv")
    no = fiskeridir_shares()
    no.to_csv(config.DERIVED / "fiskeridir_shares.csv", index=False)
    stocks = {c: s.split(";") for c, s in zip(cand["code"], cand["ram_stocks"].fillna(""))}
    res = evaluate(cand, stocks, st, no)
    res.to_csv(config.DERIVED / "inclusion_part2.csv", index=False)
    print(res[["code", "Name_En", "iii", "iii_max_share_stecf", "iii_max_share_norway", "iv_b",
               "pass_part2"]].to_string())


if __name__ == "__main__":
    main()

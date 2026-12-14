"""Stage 01x (exploratory): the inclusion rule with the one change of the notes of 14 December 2026.

Criterion (iv) also admits a stock with no B/B0 or B/Bmsy when RAM v4.66 reports its spawning
biomass relative to the management target (SSBdivSSBmgt) and its most recent assessment in RAM
(assessment.mostrecent = 999) is by ICES (assessor.mgmt = "ICES"), so that the target is
MSY Btrigger. Everything else is the registered rule, run by the same functions.

Part 1x: species, (ii-a), (iv-a) with the change, for all items  -> data/derived/inclusion_x_part1.csv
Part 2x: (iii), (iv-b) with the change, for the items passing 1x -> data/derived/inclusion_x_part2.csv
Run from the repository root:  python code/01x_inclusion_exploratory.py [--reuse-stecf]
"""

import importlib
import io
import json
import sys
import zipfile

import pandas as pd

import config

p1 = importlib.import_module("01_inclusion")
p2 = importlib.import_module("01_inclusion_part2")


def ram_stocks_x():
    s = p1.ram_stocks()
    raw = zipfile.ZipFile(p1.RAM_ZIP).read(p1.RAM_XLSX)
    read = lambda sheet: pd.read_excel(io.BytesIO(raw), sheet_name=sheet, engine="openpyxl")
    ts = read("timeseries_values_views")
    mgt = ts.groupby("stockid")["SSBdivSSBmgt"].count().rename("n_SSBdivSSBmgt")
    a = read("assessment")
    a = a[a["mostrecent"] == 999][["stockid", "assessorid"]]
    a = a.merge(read("assessor")[["assessorid", "mgmt"]], on="assessorid", how="left")
    s = s.merge(mgt, on="stockid", how="left").merge(a, on="stockid", how="left")
    s["n_SSBdivSSBmgt"] = s["n_SSBdivSSBmgt"].fillna(0)
    s["ices_mgt"] = ~s["relative_biomass"] & (s["n_SSBdivSSBmgt"] > 0) & (s["mgmt"] == "ICES")
    s["admitted_x"] = s["relative_biomass"] | s["ices_mgt"]
    return s


def iv_a_x(items, s):
    ok = s[s["admitted_x"]]
    cache = json.loads(p1.WORMS_CACHE.read_text()) if p1.WORMS_CACHE.exists() else {}
    rows = []
    for _, r in items.iterrows():
        n = p1.norm(r["Scientific_Name"])
        m = ok[(ok["name_a"] == n) | (ok["name_b"] == n)] if n else ok.iloc[0:0]
        how = "exact name" if len(m) else ""
        if not len(m) and r["species"] and r["ii_a"]:
            w = p1.worms_names(r["Scientific_Name"], cache)
            alt = {p1.norm(x) for x in w["names"]} - {n}
            m = ok[(ok["name_a"].isin(alt) | ok["name_b"].isin(alt))
                   & pd.to_numeric(ok["WoRMStaxonID"], errors="coerce").isin(w["valid_ids"])]
            how = "WoRMS accepted name or synonym" if len(m) else "no match (exact name and WoRMS tried)"
        rows.append({"code": r["code"], "iv_a_x": len(m) > 0, "ram_match_x": how,
                     "ram_stocks_x": ";".join(sorted(m["stockid"])),
                     "ram_stocks_x_ices_mgt": ";".join(sorted(m[m["ices_mgt"]]["stockid"]))})
    p1.WORMS_CACHE.write_text(json.dumps(cache, indent=1, sort_keys=True))
    return pd.DataFrame(rows)


def part1x():
    w, sp = p1.fao_world()
    ii = p1.criterion_ii(w).merge(sp, on="code", how="left")
    ii["species"] = ii["Scientific_Name"].map(p1.is_species)
    ii = ii.sort_values(["q_2024_t", "last_year", "q_last_year_t"], ascending=False).reset_index(drop=True)
    ii.insert(0, "rank", range(1, len(ii) + 1))
    out = ii.merge(iv_a_x(ii, ram_stocks_x()), on="code", how="left")
    out["pass_part1x"] = out["species"] & out["ii_a"] & out["iv_a_x"]
    cols = ["rank", "code", "Scientific_Name", "Name_En", "species", "years_quantity", "years_price",
            "q_2024_t", "ii_a", "iv_a_x", "ram_match_x", "ram_stocks_x", "ram_stocks_x_ices_mgt",
            "pass_part1x"]
    out[cols].to_csv(config.DERIVED / "inclusion_x_part1.csv", index=False)
    return out[cols]


def part2x(out):
    cand = out[out["pass_part1x"]].copy()
    st = p2.stecf_table(set(cand["code"]), config.DERIVED / "stecf_shares_x.csv")
    no = p2.fiskeridir_shares()
    stocks = {c: s.split(";") for c, s in zip(cand["code"], cand["ram_stocks_x"].fillna(""))}
    res = p2.evaluate(cand, stocks, st, no).rename(columns={"pass_part2": "pass_part2x"})
    res.to_csv(config.DERIVED / "inclusion_x_part2.csv", index=False)
    return res


if __name__ == "__main__":
    out = part1x()
    new = out[out["pass_part1x"] & (out["ram_stocks_x_ices_mgt"] != "")]
    print(f"items: {len(out)}; pass part 1x: {out['pass_part1x'].sum()} "
          f"(of which through an ICES management target: {len(new)})")
    print(new[["rank", "code", "Scientific_Name", "Name_En", "ram_stocks_x_ices_mgt"]].to_string())
    res = part2x(out)
    print(res[["code", "Name_En", "iii", "iii_max_share_stecf", "iii_max_share_norway", "iv_b",
               "pass_part2x"]].to_string())
    print(res[res["pass_part2x"]][["code", "iv_b_matches"]].to_string(max_colwidth=400))

"""Stage 01: apply the inclusion rule of the pre-analysis plan to every farmed item.

Follows pap/implementation_notes.md, entry of 5 December 2026. Part 1 (this file, run
first) evaluates, for every item of the FAO aquaculture list:
  - whether the item is a species (Decision A);
  - criterion (ii), both readings, with (ii-a) governing (Decision C);
  - criterion (iv-a): a RAM v4.66 stock of the species with biomass relative to B0 or Bmsy.
Criteria (iii), (iv-b), (i) and (v) are evaluated only for items that pass (ii-a) and (iv-a)
(Decision B), in part 2.

Writes data/derived/inclusion_part1.csv. Run from the repository root:
    python code/01_inclusion.py
"""

import io
import json
import re
import time
import urllib.parse
import urllib.request
import zipfile

import pandas as pd

import config

FAO_ZIP = config.RAW / "fao" / "Aquaculture_2026.1.0.zip"
RAM_ZIP = config.RAW / "ram" / "RAMLDB_v4.66.zip"
RAM_XLSX = "RAMLDB v4.66/Excel/RAMLDB v4.66 (assessment data only).xlsx"
LATEST = 2024


def norm(name):
    return re.sub(r"\s+", " ", str(name)).strip().lower() if isinstance(name, str) else ""


def is_species(name):
    """A binomial (genus + epithet), optionally with a subspecies; no groups or hybrids."""
    if not isinstance(name, str):
        return False
    words = name.strip().split()
    if len(words) not in (2, 3):
        return False
    genus, rest = words[0], words[1:]
    if not re.fullmatch(r"[A-Z][a-z]+", genus):
        return False
    return all(re.fullmatch(r"[a-z][a-z-]+", w) for w in rest) and \
        not any(w in ("spp", "sp", "x", "nei") for w in rest)


def fao_world():
    z = zipfile.ZipFile(FAO_ZIP)
    q = pd.read_csv(z.open("Aquaculture_Quantity.csv"))
    v = pd.read_csv(z.open("Aquaculture_Value.csv"))
    sp = pd.read_csv(z.open("CL_FI_SPECIES_GROUPS.csv"), dtype=str)
    q = q[q["MEASURE"] == "Q_tlw"]
    v = v[v["MEASURE"] == "V_USD_1000"]
    key = ["SPECIES.ALPHA_3_CODE", "PERIOD"]
    qw = q.groupby(key, as_index=False)["VALUE"].sum().rename(columns={"VALUE": "q_t"})
    vw = v.groupby(key, as_index=False)["VALUE"].sum().rename(columns={"VALUE": "v_usd1000"})
    w = qw.merge(vw, on=key, how="left").fillna({"v_usd1000": 0.0})
    w = w.rename(columns={"SPECIES.ALPHA_3_CODE": "code", "PERIOD": "year"})
    sp = sp.rename(columns={"3A_Code": "code"})[
        ["code", "Scientific_Name", "Name_En", "ISSCAAP_Group_En"]]
    return w, sp


def criterion_ii(w):
    pos = w[w["q_t"] > 0]
    g = pos.groupby("code")
    out = pd.DataFrame({
        "years_quantity": g["year"].nunique(),
        "years_price": pos[pos["v_usd1000"] > 0].groupby("code")["year"].nunique(),
        "first_year": g["year"].min(),
        "last_year": g["year"].max(),
    }).fillna({"years_price": 0}).astype({"years_price": int})
    latest = pos[pos["year"] == LATEST].set_index("code")["q_t"].rename("q_2024_t")
    last_q = pos.sort_values("year").groupby("code").tail(1).set_index("code")["q_t"].rename("q_last_year_t")
    out = out.join(latest).join(last_q).fillna({"q_2024_t": 0.0}).reset_index()
    out["ii_a"] = (out["years_quantity"] >= 15) & (out["years_price"] >= 10)
    out["ii_b"] = out["years_price"] >= 15
    return out


def ram_stocks():
    z = zipfile.ZipFile(RAM_ZIP)
    raw = z.read(RAM_XLSX)
    read = lambda sheet: pd.read_excel(io.BytesIO(raw), sheet_name=sheet, engine="openpyxl")
    stock = read("stock")
    tax = read("taxonomy")[["tsn", "FAOscientificname", "FAOcode", "WoRMStaxonID"]]
    ts = read("timeseries_values_views")
    bio = read("bioparams_values_views")[["stockid", "TB0", "SSB0"]]
    has = ts.groupby("stockid").agg(
        n_TBdivTBmsy=("TBdivTBmsy", "count"), n_SSBdivSSBmsy=("SSBdivSSBmsy", "count"),
        n_TB=("TB", "count"), n_SSB=("SSB", "count")).reset_index()
    s = stock.merge(tax, on="tsn", how="left").merge(has, on="stockid", how="left").merge(
        bio, on="stockid", how="left")
    s = s.fillna({c: 0 for c in ["n_TBdivTBmsy", "n_SSBdivSSBmsy", "n_TB", "n_SSB"]})
    s["relative_biomass"] = (s["n_TBdivTBmsy"] > 0) | (s["n_SSBdivSSBmsy"] > 0) | \
        ((s["n_TB"] > 0) & s["TB0"].notna()) | ((s["n_SSB"] > 0) & s["SSB0"].notna())
    s["name_a"] = s["scientificname"].map(norm)
    s["name_b"] = s["FAOscientificname"].map(norm)
    return s


WORMS = "https://www.marinespecies.org/rest/"
WORMS_CACHE = config.DERIVED / "worms_names.json"


def worms_get(path):
    req = urllib.request.Request(WORMS + path, headers={"User-Agent": "When-Will-Farming-End-Fishing/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            body = r.read()
    except urllib.error.HTTPError as e:
        if e.code in (204, 404):
            return []
        raise
    return json.loads(body) if body else []


def worms_names(name, cache):
    """Valid AphiaIDs, accepted names and synonyms in WoRMS of an exact scientific name (cached)."""
    if name in cache:
        return cache[name]
    recs = worms_get("AphiaRecordsByName/" + urllib.parse.quote(name) + "?like=false&marine_only=false")
    names, ids = set(), set()
    for r in recs or []:
        if r.get("valid_AphiaID"):
            ids.add(int(r["valid_AphiaID"]))
            names.add(r.get("valid_name") or "")
    for i in sorted(ids):
        for syn in worms_get(f"AphiaSynonymsByAphiaID/{i}") or []:
            names.add(syn.get("scientificname") or "")
        time.sleep(0.2)
    cache[name] = {"valid_ids": sorted(ids), "names": sorted(n for n in names if n)}
    time.sleep(0.2)
    return cache[name]


def criterion_iv_a(items, s):
    ok = s[s["relative_biomass"]]
    only_mgt = s[~s["relative_biomass"]]
    cache = json.loads(WORMS_CACHE.read_text()) if WORMS_CACHE.exists() else {}
    rows = []
    for _, r in items.iterrows():
        n = norm(r["Scientific_Name"])
        m = ok[(ok["name_a"] == n) | (ok["name_b"] == n)] if n else ok.iloc[0:0]
        how = "exact name" if len(m) else ""
        if not len(m) and r["species"] and r["ii_a"]:
            w = worms_names(r["Scientific_Name"], cache)
            alt = {norm(x) for x in w["names"]} - {n}
            # A synonym can be spelled like another taxon's accepted name (e.g. Chrysophrys auratus),
            # so a match through WoRMS also needs RAM's WoRMS taxon ID to be the same valid taxon.
            m = ok[(ok["name_a"].isin(alt) | ok["name_b"].isin(alt))
                   & pd.to_numeric(ok["WoRMStaxonID"], errors="coerce").isin(w["valid_ids"])]
            how = "WoRMS accepted name or synonym" if len(m) else "no match (exact name and WoRMS tried)"
        other = only_mgt[(only_mgt["name_a"] == n) | (only_mgt["name_b"] == n)] if n else only_mgt.iloc[0:0]
        rows.append({"code": r["code"], "iv_a": len(m) > 0, "ram_stocks": ";".join(sorted(m["stockid"])),
                     "ram_match": how,
                     "ram_stocks_without_B0_or_Bmsy": ";".join(sorted(other["stockid"]))})
    WORMS_CACHE.write_text(json.dumps(cache, indent=1, sort_keys=True))
    return pd.DataFrame(rows)


def main():
    w, sp = fao_world()
    ii = criterion_ii(w).merge(sp, on="code", how="left")
    ii["species"] = ii["Scientific_Name"].map(is_species)
    ii = ii.sort_values(["q_2024_t", "last_year", "q_last_year_t"], ascending=False).reset_index(drop=True)
    ii.insert(0, "rank", range(1, len(ii) + 1))
    iv = criterion_iv_a(ii, ram_stocks())
    out = ii.merge(iv, on="code", how="left")
    out["pass_part1"] = out["species"] & out["ii_a"] & out["iv_a"]
    config.DERIVED.mkdir(parents=True, exist_ok=True)
    cols = ["rank", "code", "Scientific_Name", "Name_En", "ISSCAAP_Group_En", "species",
            "years_quantity", "years_price", "first_year", "last_year", "q_2024_t", "ii_a", "ii_b",
            "iv_a", "ram_match", "ram_stocks", "ram_stocks_without_B0_or_Bmsy", "pass_part1"]
    out[cols].to_csv(config.DERIVED / "inclusion_part1.csv", index=False)
    print(f"items: {len(out)}; species: {out['species'].sum()}; (ii-a): {(out['species'] & out['ii_a']).sum()}; "
          f"(ii-a) and (iv-a): {out['pass_part1'].sum()}")


if __name__ == "__main__":
    main()

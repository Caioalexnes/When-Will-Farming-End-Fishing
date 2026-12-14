"""Stage 01, final file: one row per item with the outcome of every criterion.

Joins part 1 (species, (ii), (iv-a)), part 2 ((iii), (iv-b)) and the criteria checked by hand
((i), (v); data/derived/criterion_i_v.csv), and writes pap/inclusion_<date>.csv, the dated file the
pre-analysis plan asks for. Run from the repository root:  python code/01_inclusion_final.py 2026-12-08
"""

import sys

import pandas as pd

import config


def main(date):
    p1 = pd.read_csv(config.DERIVED / "inclusion_part1.csv")
    p2 = pd.read_csv(config.DERIVED / "inclusion_part2.csv").drop(columns=["Scientific_Name", "Name_En"])
    hand = pd.read_csv(config.DERIVED / "criterion_i_v.csv")
    d = p1.merge(p2, on="code", how="left")
    for crit in ("i", "v"):
        h = hand[hand["criterion"] == crit].set_index("code")
        d[f"{crit}_result"] = d["code"].map(h["result"])
        d[f"{crit}_source"] = d["code"].map(h["source"])
    if "i" in hand["criterion"].values:
        d["i_quote"] = d["code"].map(hand[hand["criterion"] == "i"].set_index("code")["quote"])

    def outcome(r):
        if not r["species"]:
            return "fail", "not a species"
        if not r["ii_a"]:
            return "fail", f"(ii-a): {r['years_quantity']} years with quantity, {r['years_price']} with a price"
        if not r["iv_a"]:
            extra = " (RAM has only biomass relative to a management target)" if isinstance(
                r["ram_stocks_without_B0_or_Bmsy"], str) else ""
            return "fail", "(iv-a): no RAM stock with B/B0 or B/Bmsy" + extra
        if not r["iii"]:
            return "fail", "(iii): no segment or vessel group with the species at 50% of value in 3 years with costs"
        if not r["iv_b"]:
            return "fail", "(iv-b): no RAM stock with B/B0 or B/Bmsy in an area where a qualifying segment lands it"
        if r["i_result"] != "pass":
            return "fail", "(i): farming relies on wild-caught seed" if r["i_result"] == "fail" else "(i) not checked"
        if r["v_result"] != "pass":
            return "fail", "(v): license"
        return "pass", ""

    d[["included", "reason"]] = d.apply(lambda r: pd.Series(outcome(r)), axis=1)
    for c in ("iii", "iv_b"):
        d[c] = d[c].map({True: "pass", False: "fail"}).where(d["pass_part1"], "not evaluated")
    # (i) and (v) were checked by hand only for items that passed (iii) and (iv-b); the hand file
    # also holds checks made for the exploratory analysis, which do not belong here.
    reached = d["pass_part1"] & (d["iii"] == "pass") & (d["iv_b"] == "pass")
    for c in ("i_result", "v_result"):
        d[c] = d[c].where(reached, "not evaluated")
    for c in ("i_source", "v_source", "i_quote"):
        d[c] = d[c].where(reached)
    out = config.PAP / f"inclusion_{date}.csv"
    d.to_csv(out, index=False)
    print(out.name, "items:", len(d), "included:", (d["included"] == "pass").sum())
    print(d["reason"].str.extract(r"^(\(\w+-?\w*\)|not a species)")[0].value_counts().to_string())


if __name__ == "__main__":
    main(sys.argv[1])

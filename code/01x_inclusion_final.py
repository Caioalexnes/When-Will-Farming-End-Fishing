"""Stage 01x (exploratory), final file: one row per item with the outcome of every criterion,
under the one change of the notes of 14 December 2026 (criterion (iv) admits ICES stocks with
spawning biomass relative to MSY Btrigger).

Joins data/derived/inclusion_x_part1.csv, inclusion_x_part2.csv and the criteria checked by hand
(data/derived/criterion_i_v.csv), and writes pap/inclusion_exploratory_<date>.csv.
Run from the repository root:  python code/01x_inclusion_final.py 2026-12-14
"""

import sys

import pandas as pd

import config


def main(date):
    a = pd.read_csv(config.DERIVED / "inclusion_x_part1.csv")
    b = pd.read_csv(config.DERIVED / "inclusion_x_part2.csv").drop(columns=["Scientific_Name", "Name_En"])
    hand = pd.read_csv(config.DERIVED / "criterion_i_v.csv")
    d = a.merge(b, on="code", how="left")
    for crit in ("i", "v"):
        h = hand[hand["criterion"] == crit].drop_duplicates("code", keep="last").set_index("code")
        d[f"{crit}_result"] = d["code"].map(h["result"])
        d[f"{crit}_source"] = d["code"].map(h["source"])
    d["i_quote"] = d["code"].map(hand[hand["criterion"] == "i"].drop_duplicates("code", keep="last")
                                 .set_index("code")["quote"])

    def outcome(r):
        if not r["species"]:
            return "fail", "not a species"
        if not r["ii_a"]:
            return "fail", f"(ii-a): {r['years_quantity']} years with quantity, {r['years_price']} with a price"
        if not r["iv_a_x"]:
            return "fail", "(iv-a): no RAM stock with B/B0, B/Bmsy or (ICES) SSB/MSY Btrigger"
        if not r["iii"]:
            return "fail", "(iii): no segment or vessel group with the species at 50% of value in 3 years with costs"
        if not r["iv_b"]:
            return "fail", "(iv-b): no admitted RAM stock in an area where a qualifying segment lands it"
        if r["i_result"] != "pass":
            return "fail", "(i): farming relies on wild-caught seed" if r["i_result"] == "fail" else "(i) not checked"
        if r["v_result"] != "pass":
            return "fail", "(v): license"
        return "pass", ""

    d[["included", "reason"]] = d.apply(lambda r: pd.Series(outcome(r)), axis=1)
    for c in ("iii", "iv_b"):
        d[c] = d[c].map({True: "pass", False: "fail"}).where(d["pass_part1x"], "not evaluated")
    for c in ("i_result", "v_result"):
        d[c] = d[c].where(d["pass_part1x"] & (d["iv_b"] == "pass") & (d["iii"] == "pass"), "not evaluated")
    d.insert(0, "analysis", "exploratory (notes of 14 December 2026)")
    out = config.PAP / f"inclusion_exploratory_{date}.csv"
    d.to_csv(out, index=False)
    print(out.name, "items:", len(d), "included:", (d["included"] == "pass").sum(),
          list(d[d["included"] == "pass"]["Name_En"]))
    print(d["reason"].str.extract(r"^(\(\w+-?\w*\)|not a species)")[0].value_counts().to_string())


if __name__ == "__main__":
    main(sys.argv[1])

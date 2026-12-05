# Implementation notes

Dated decisions that fix details the pre-analysis plan (version 1.0, doi:10.5281/zenodo.24853134,
tag `pap-v1.0`) leaves open. Each entry is committed before the stage it governs is run, and the
paper cites it as "notes, <date>". Any departure from the plan is listed here and in the paper.

## 5 December 2026: stages 00 (download) and 01 (inclusion rule)

Status: approved by the author on 5 December 2026, before stage 01 was run. The author's choices on
the four open points are marked below (Decisions A to D).

### What had been opened before this entry

Stage 00 downloaded the files below. Before writing this entry, only their file lists, column
names, code lists (species names and codes, units, status flags, regions) and the FAO ReadMe were
opened. No series of quantities, values, costs, landings or biomass was opened, tabulated or
summed.

### Stage 00: sources and versions

| File | Source | Version | License |
|---|---|---|---|
| `data/raw/fao/Aquaculture_2026.1.0.zip` | FAO, Global aquaculture production | 2026.1.0, 1950-2024, released 31 March 2026 | CC BY 4.0 (FAO ReadMe) |
| `data/raw/fao/Capture_2026.1.0.zip` | FAO, Global capture production | 2026.1.0, 1950-2024 | CC BY 4.0 (FAO ReadMe) |
| `data/raw/ram/RAMLDB_v4.66.zip` | RAM Legacy Stock Assessment Database | v4.66, 6 November 2024, doi:10.5281/zenodo.14043031 | CC BY 4.0 |
| `data/raw/stecf/stecf_25-07_data.zip` | STECF, 2025 Annual Economic Report on the EU fishing fleet (STECF 25-07) | data of 2008-2023 | CC BY 4.0 (Commission Decision 2011/833/EU, stated in the report) |

- RAM: the assessment-only database, not the "extended" one, which adds stocks whose biomass
  comes from RAM's own surplus-production fits rather than from an assessment.
- The Norwegian profitability survey of the fishing fleet (Fiskeridirektoratet, tables by vessel
  group) is downloaded in stage 01, if criterion (iii) reaches it.
- URL, time of download, size and SHA-256 of each file are in `data/raw/download_log.csv`;
  checksums in `DATA_SHA256SUMS.txt`. Files over 50 MB (RAM, STECF) are not committed, because
  GitHub refuses files over 100 MB; copies go to the Zenodo data record.

### Stage 01: how the rule is applied

1. **List.** Every item of `Aquaculture_Quantity.csv` with a quantity in tonnes live weight
   (measure `Q_tlw`) above zero in at least one year, summed over countries, areas and
   environments. Items are ordered by world quantity in 2024, the latest year; items without
   2024 production follow, by their last year with production and its quantity.
2. **Species.** The rule is written for species. An item whose scientific name is not a
   binomial (FAO "nei" items, genera, families, mixed groups) is recorded as failing, with the
   reason "not a species". *(Decision A: approved.)*
3. **Order of evaluation.** Criterion (ii) and the first half of (iv) are mechanical and are
   evaluated for every item. Criterion (iii), the second half of (iv), (i) and (v) are evaluated
   only for items that pass (ii) and (iv-a); the others are recorded as "not evaluated", with the
   criterion they failed. The rule requires every criterion, so the order does not change which
   species enter. *(Decision B: approved.)*
4. **Criterion (ii).** A year counts when world quantity is above zero; it has a price when world
   quantity and world value (`V_USD_1000`) are both above zero. Both readings of the rule are
   recorded: (ii-a) at least 15 years with quantity and at least 10 years with a price;
   (ii-b) at least 15 years with a price. *(Decision C: reading (ii-a) governs, because it is the only
   one in which both numbers of the rule do something; (ii-b) is recorded alongside.)*
5. **Criterion (iv-a).** RAM v4.66 has at least one stock of the species with a series of total
   or spawning biomass relative to unfished biomass or to biomass at maximum sustainable yield
   (`TBdivTBmsy`, `SSBdivSSBmsy`, or total or spawning biomass with `TB0` or `SSB0`). Names are
   matched exactly after removing case and extra spaces; for an item that passes (ii) without an
   exact match, its accepted name and synonyms in the World Register of Marine Species (WoRMS)
   are tried.
6. **Criterion (iii).** The sources searched are those in Table 1 of the plan that report fleet
   costs: the STECF report (EU fleet segments) and the Fiskeridirektoratet profitability survey
   (Norwegian vessel groups). *(Decision D: only these two sources. Adding other national cost
   surveys case by case would choose sources after seeing what exists.)* A segment qualifies for species *j* if *j* makes up
   at least 50% of the segment's value of landings in at least 3 years for which the source also
   reports the segment's costs; the 3 years need not be consecutive. STECF species codes are the
   FAO 3-alpha codes, so items are matched by code.
7. **Criterion (iv-b).** The RAM stock is in an FAO major fishing area where the qualifying
   segment lands the species (STECF landings by FAO sub-region; Norwegian vessel groups: area 27).
8. **Criterion (i).** The FAO Cultured Aquatic Species fact sheet of the species: it passes if the
   fact sheet reports that seed for commercial farming is produced in hatcheries, and fails if it
   reports that farming relies mainly on wild-caught seed. The sentence is quoted in the output
   file. Without a fact sheet, a peer-reviewed source, also quoted.
9. **Criterion (v).** The license of each source used in (ii) to (iv), with its URL.
10. **Output.** `pap/inclusion_<date>.csv`, one row per item, with the result of each criterion
    (pass, fail or not evaluated), the reason, and the numbers used (years with quantity, years
    with a price, RAM stocks, segments and years). It is committed before stage 02 runs and
    before any series is related to another.

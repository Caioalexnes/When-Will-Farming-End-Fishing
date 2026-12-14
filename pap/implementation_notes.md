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

## 5 December 2026, later: after part 1 of stage 01

Status: approved by the author on 8 December 2026, before part 2 of stage 01 (criteria (iii),
(iv-b), (i) and (v)) was run.

### What had been run before this entry

Part 1 of stage 01 (`code/01_inclusion.py`), as fixed in the entry above: whether each item is a
species, criterion (ii) and criterion (iv-a), for all 769 items. Output:
`data/derived/inclusion_part1.csv`. No series was related to another; no cost or landings series
was opened.

### Clarification of criterion (iv-a): matches through WoRMS

A synonym can be spelled like the accepted name of another taxon. Part 1 first matched *Sparus
aurata* (gilthead seabream) to New Zealand snapper stocks, because WoRMS lists "Chrysophrys
auratus" among the old names of *S. aurata*, and that is also the accepted name of the snapper.
A match through WoRMS therefore also requires the RAM stock's WoRMS taxon ID to be the same valid
taxon as the FAO species. This removes that one false match and adds none. *(Decision E: approved.)*

### Note on criterion (iv-a): biomass relative to a management target

For many stocks, mostly those assessed by ICES (European seabass, common sole, the cod stocks of
the Northeast Atlantic), RAM reports spawning biomass only relative to a management target (MSY
Btrigger), not to unfished biomass or to biomass at MSY. RAM's field `BdivBmsypref` falls back on
that target when no MSY ratio exists. The plan asks for B/B0 or B/Bmsy, so these stocks do not
satisfy (iv-a); the output lists them in the column `ram_stocks_without_B0_or_Bmsy`. Nothing is
changed.

### Criterion (iii): what "reports the segment's costs" means

- **STECF.** A segment reports its costs in a year when it has a value (zero included) for each of
  the seven cost items that STECF subtracts to obtain net profit: personnel costs, value of unpaid
  labour, energy costs, repair and maintenance costs, other variable costs, other non-variable
  costs and consumption of fixed capital. Lease payments for quota are left out, as STECF also
  does, because they transfer rent between fishers. The share of a species is its value of
  landings (`totvallandg`, euro) over the segment's value of landings of all species, both summed
  over sub-regions, from the sheets "FS_landings FAO" of the fleet-segment file. A segment is the
  STECF fleet segment (`fs_name`) as published, clusters included. *(Decision F: approved.)*
- **Fiskeridirektoratet.** A vessel group reports its costs in every year for which the survey
  publishes its income statement (operating costs and depreciation). The share of a species is its
  first-hand value over the group's first-hand value of all species, from the same table.

## 8 December 2026: record of part 2 of stage 01 (no new decision)

- The Fiskeridirektoratet tables by vessel group (17 files, 2009-2025) were downloaded by stage 00
  on 8 December 2026 and added to `data/raw/download_log.csv`. They hold an income statement and a
  table of first-hand value by species for each group; the total row reads "Total alle fiskeslag"
  (2011-2013: "Totalt alle fiskeslag"). Their license is still to verify; nothing from them goes
  into a figure before it is.
- Code fix, no change of rule: STECF writes FAO major areas as "Area 27" and RAM as "27". The first
  run of part 2 compared them as text and found no area in common for any species; the run
  recorded here compares the area numbers.
- Criterion (i) was checked for the one item that passed (ii) to (iv), Atlantic bluefin tuna,
  in its FAO Cultured Aquatic Species fact sheet; the sentence is quoted in
  `data/derived/criterion_i_v.csv`.
- Result, in `pap/inclusion_2026-12-08.csv`: no item satisfies all five criteria. Of the 769
  items, 176 are not species, 275 fail (ii-a), 299 fail (iv-a), 16 fail (iii), 2 fail (iv-b)
  (Atlantic cod, turbot) and 1 fails (i) (Atlantic bluefin tuna).

## 14 December 2026: exploratory analysis

Status: approved by the author on 14 December 2026, before anything in it was run.

### Why, and what had been seen

The registered rule admits no species (`pap/inclusion_2026-12-08.csv`). On 14 December 2026 the
author chose to report that result as it stands and to add an exploratory analysis, reported in a
separate section and not counted as a test of P1 to P4, as the plan's interpretation rules allow
("Analyses not in this plan are reported in a separate section, as exploratory").

Seen before this entry: the outcome of every criterion for the 769 items; for the 19 items that
passed part 1, the shares of each species in the value of landings of STECF segments and
Norwegian vessel groups, and whether each segment reported its costs in each year; and the list
of RAM stocks with biomass relative only to a management target. No price, no cost value and no
biomass value has been opened.

### The one change: criterion (iv)

A stock also satisfies (iv-a) and (iv-b) when no B/B0 or B/Bmsy exists for it, RAM v4.66 reports
its spawning biomass relative to the management target (`SSBdivSSBmgt`), and its most recent
assessment in RAM is by ICES (`assessment.mostrecent`, `assessor.mgmt` = "ICES"), so that the
target is MSY Btrigger. Every other criterion and Decisions A to F stay as registered. The rule
is re-run for all 769 items with this change, and the result is written to a dated file and
committed before any price or cost series is opened. No species is added or removed by judgment.

### Conversion to X/K

The plan sets X/K = (B/Bmsy)/2 when B0 is not reported. For the stocks admitted by this entry,
B/Bmsy is taken as 0.5 x SSB/MSY Btrigger, following the approximation MSY Btrigger = 0.5 Bmsy of
Froese, Tsikliras, Scarcella and Gascuel (2021), Marine Policy 125, 104282,
doi:10.1016/j.marpol.2020.104282. Hence X/K = SSB/(4 MSY Btrigger).

Sensitivity: MSY Btrigger = Bmsy, so X/K = SSB/(2 MSY Btrigger). This doubles X/K and the
minimum cost of capture, and so gives later dates. Both are reported.

### Salmon

As in the plan, salmon is the case that motivated P1 and is reported apart. It has no RAM stock
under either rule, so its dates are not computed. Its P1 relation is reported if a series of the
wild price of Atlantic salmon with at least ten years exists in the sources of Table 1 of the
plan (STECF, NOAA); otherwise the paper says that no such series exists.

### Everything else

Estimation, projection, scenarios, uncertainty and the rules for P1 to P4 are those of the plan,
applied to the species admitted by this entry. Their results carry the label "exploratory"
wherever they appear, including the abstract and the conclusion, which state the registered
result first.

## 14 December 2026: record of the exploratory run (no new decision)

- Code fix in the registered part 2, found while preparing this run: the Norwegian tables list
  turbot as "Piggvar", and that name had been left out, so turbot's share in Norwegian vessel
  groups was read as zero. With the name, its highest share in any group and year is 1%, so no
  outcome of the registered rule changes. `pap/inclusion_2026-12-08.csv` is kept as it was
  committed; `data/derived/inclusion_part2.csv` is the rerun with the name. Every species name
  in the 2009-2025 tables was listed and checked against the candidates; tunas appear only as a
  group, which is not assigned to a species.
- The rule with the change of the entry above was run for all 769 items
  (`code/01x_inclusion_exploratory.py`, `code/01x_inclusion_final.py`). Part 1 admits 21 items,
  4 of them through an ICES management target (European seabass, turbot, Atlantic cod, common
  sole). Criteria (iii) and (iv-b) leave European seabass, Atlantic bluefin tuna, Atlantic cod and
  common sole. Criterion (i), from the FAO fact sheets quoted in
  `data/derived/criterion_i_v.csv`, admits seabass, cod and sole, whose seed comes from
  hatcheries (sole broodstock is caught in the wild and spawns in captivity), and excludes bluefin
  tuna, as in the registered run.
- Result, in `pap/inclusion_exploratory_2026-12-14.csv`: European seabass, Atlantic cod and
  common sole. No price or cost series had been opened when this file was written.

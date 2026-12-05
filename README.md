# When will farming end fishing? The cost crossing between farmed and wild fish

Code, data and pre-analysis plan for a paper by Caio A. F. Cunha (independent researcher, ORCID
[0009-0008-2153-901X](https://orcid.org/0009-0008-2153-901X)) on when, species by species, farming makes
the commercial capture of a farmable species unprofitable.

World capture of aquatic animals has stayed between 86 and 94 million tonnes a year since the late
1980s, while aquaculture overtook it in 2022. In a standard bioeconomic model in which farmed fish compete
with an open-access fishery, capture of a farmable species starts to retreat when the price of farmed fish
undercuts the current cost of catching it, and ends when it undercuts the cost of catching it from an
unfished stock, net of subsidies and of any premium paid for wild fish. That minimum cost equals today's
cost per tonne times the stock's depletion ratio, so it can be measured. The paper projects the two dates
for each species that meets a rule fixed in advance, with and without subsidies and, where it can be
measured, with and without the rent of scarce farming space.

## Status

| Stage | State |
|---|---|
| Paper draft | `paper/`, results pending |
| Pre-analysis plan | `pap/fishing_pap.tex`, version 1.0, to be deposited on Zenodo before any species-level data are downloaded |
| Data | not yet downloaded; sources and licenses in `data/README.md` |
| Code | not yet written; order of the scripts in `code/README.md` |

The design is predictive. The dates are projections under stated assumptions, not causal estimates.

## Repository

- `paper/`: the paper in LaTeX and its bibliography.
- `pap/`: the pre-analysis plan, and the dated files that fix the details of each stage before it is run.
- `data/`: the raw data files, once downloaded, with their sources.
- `code/`: numbered scripts that reproduce every number.
- `DATA_SHA256SUMS.txt`: SHA-256 checksums of every data file.

## License

Code under the MIT License. Text of the paper and of the plan: all rights reserved by the author until
publication. Each data file keeps the license of its source, listed in `data/README.md`.

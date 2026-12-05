# Code

Scripts are written after the pre-analysis plan is deposited and run in this order:

1. `00_download.py`: downloads every source file and records its URL, date and checksum.
2. `01_inclusion.py`: applies the inclusion rule of the plan to every farmed species and writes the
   outcome of each criterion to a dated file in `pap/`, before any series is related to another.
3. `02_learning.py`: learning curves and break tests.
4. `03_capture_cost.py`: cost of capture, depletion ratios and minimum cost of capture.
5. `04_dates.py`: projected dates, scenarios and resampled intervals.
6. `05_predictions.py`: tests of P1 to P4.
7. `06_figures.py`: figures of the paper.

`config.py` holds the paths and the random seed (20261204).

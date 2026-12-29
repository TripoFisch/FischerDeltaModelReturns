# Do several flows over the same bed exaggerate confidence?

Registered December 29, 2026 UTC before evaluating this experiment.

The held laboratory rows include three or four runs per arrangement. Does a result persist when the independent unit is the bed?

Using only the 33 withheld configurations, summarize each setup's measured-flow depth error at fixed slope. Generate 5,000 paired resamples of setups drawn uniformly with replacement at NumPy seed 292026. Report observed paired wins and empirical 2.5 and 97.5 percentile changes in root mean square depth error relative to both fixed and fitted Sturgeon Manning controls, along with any meaningful losses. Retain comparisons by each of the three held arrangement blocks and repeat after omitting each block.

The paired uncertainty limits on reduction must exclude zero and the direction must persist across all blocks. The spread describes these arrangements alone and assumes setup independence. It does not bound field uncertainty.

Sturgeon 2.1.3 research against measured stream hydraulics in Chen et al. (2025), DOI 10.1029/2024WR039242 and their open data DOI 10.5281/zenodo.13980275. The year is the paper date. No Bay observations or reserved forecasts are used. The experimental forcing is contemporaneous discharge or velocity, not a forecast. Keep raw data separate and record all candidate losses. No production change.

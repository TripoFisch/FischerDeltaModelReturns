# Can topographic protrusions supply an extra drag term independent of bed skin friction?

Registered December 29, 2026 UTC before evaluating this experiment.

A roughness law based only on grain size cannot represent the effect of a step or a jam. Does the variance beyond the grain scale predict extra drag?

Compare three exploratory SI laws on the same 1–11 calibration and 12–44 held setup split. Use the actual Sturgeon fixed-width Manning as baseline. Define protrusion as sqrt(max(sigma3 squared minus the squared median sigma3 in ranks 1–2, zero)). Fit one nonnegative coefficient to added squared-drag terms proportional to protrusion over radius and its square on top of Ferguson's grain resistance. Also test a reduction in flowing depth by a fitted fraction of protrusion, capped at 80% of the measured depth, recomputing radius for that section. Derive bulk velocity on the full water area. Fit against the development velocity, retain the same parameters for both slope choices and solve for depth at measured flow. Require monotonicity and no invalid states.

Require smaller velocity RMSE and relative absolute error than Sturgeon's fixed roughness on matched observations, no family worsening by more than 5%, no difference in support, finite positive results and robust sign under slope and depth perturbation. Keep each matched subset separate. Formulae developed from these same measurements establish only retrospective fit. Measured roughness must be independent of the target. No claim of improved Bay predictions.

Sturgeon 2.1.3 research against measured stream hydraulics in Chen et al. (2025), DOI 10.1029/2024WR039242 and their open data DOI 10.5281/zenodo.13980275. The year is the paper date. No Bay observations or reserved forecasts are used. The experimental forcing is contemporaneous discharge or velocity, not a forecast. Keep raw data separate and record all candidate losses. No production change.

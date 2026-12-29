# How well do the existing wide-channel methods describe obstacle flow?

Registered December 29, 2026 UTC before evaluating this experiment.

Can a single drag estimate from a plane gravel bed represent nearby reaches containing boulders, wood, steps or weirs?

Use the actual Sturgeon wide_channel constructor with fixed Manning roughness 0.035 in SI, the plane-bed median calibrated value and the plane-bed median Chezy. Also fit Manning on the pooled plane and boulder observations as a control. Estimate velocity from measured mean depth and slope, and solve for depth independently if measured discharge per width is supplied. Withhold all weir, transverse-stone and log cases from fitting. Keep separate field and compiled flume studies by identifier. No score for a missing input. Use width one only for a stated unit-width calculation.

Require smaller velocity RMSE and relative absolute error than Sturgeon's fixed roughness on matched observations, no family worsening by more than 5%, no difference in support, finite positive results and robust sign under slope and depth perturbation. Keep each matched subset separate. Formulae developed from these same measurements establish only retrospective fit. Measured roughness must be independent of the target. No claim of improved Bay predictions.

Sturgeon 2.1.3 research against measured stream hydraulics in Chen et al. (2025), DOI 10.1029/2024WR039242 and their open data DOI 10.5281/zenodo.13980275. The year is the paper date. No Bay observations or reserved forecasts are used. The experimental forcing is contemporaneous discharge or velocity, not a forecast. Keep raw data separate and record all candidate losses. No production change.

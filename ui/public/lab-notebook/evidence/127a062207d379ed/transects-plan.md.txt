# Could a single depth plus cross-stream topography distinguish obstruction from distributed drag?

Registered December 29, 2026 UTC before evaluating this experiment.

The archive does not identify obstacle types. In the development data the middle block has centerline and whole-bed relief agreeing to a few percent, whereas the last block often has much less centerline variation. Do these geometric signatures distinguish water pushed over a sill from water moving around local obstacles?

Use the one reference row only. If absolute centerline-to-bed spread difference divided by bed spread is within 5%, test a critical control. If centerline spread falls below 80% of bed spread, test a shallow exponent. Otherwise preserve Manning. Separately try a smooth blend with Gaussian scale 5% around unity and a shallow-flow ramp from 0.9 to 0.7 in the remaining weight. Include the hydrostatic simplification, half and double tolerance, the early 11 setups and all original held blocks. This is an exploratory test after seeing the development distributions, not independent validation. Do not infer which exact obstacle was present.

Require lower depth RMSE and absolute bias in all blocks both directions, distinguish success from an after-the-fact fit, and test 2% and 10% relative changes in line variation. No use of future targets or subsequent roughness at another flow. A result cannot be exported to a Bay cell without two relevant surveys.

Sturgeon 2.1.3 research against measured stream hydraulics in Chen et al. (2025), DOI 10.1029/2024WR039242 and their open data DOI 10.5281/zenodo.13980275. The year is the paper date. No Bay observations or reserved forecasts are used. The experimental forcing is contemporaneous discharge or velocity, not a forecast. Keep raw data separate and record all candidate losses. No production change.

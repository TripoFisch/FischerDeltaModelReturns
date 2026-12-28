# Are the Bay and offshore forecasts good?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/20261204-bay-offshore-quality-assessment.html) · Bay and offshore evidence assessment · 2026-12-04 · completed

Short-lead Bay temperature and some tidal timing are promising. Salinity and vertical mixing remain weak in important places; offshore currents show mixed agreement, and spill return is unvalidated. This retrospective assessment brings together existing results and a current implementation audit; it is not a new model experiment.

## Question

Which Bay and offshore capabilities have actually matched observations, where are they weak, and what does a displayed 14-day trajectory mean?

## Method

Read the frozen December 4 matched contest, the actual recovered coastal radar check, the older station and tide snapshot, the cruise profile audit, and the Bay crossing repair. Preserve their different dates, source versions, spatial support and independence limits; do not combine them into one accuracy score.

Inspect Bay and coast publication, source-model extension, station correction, layer remapping, particle views, floating drift and unsupported-phase accounting at repository baseline b0f8f6534899b89f166c0e2260b6be4eb5fc0246. No simulation, parameter adjustment or production change was made.

Verify the official NOAA source horizons, the live North Bay salinity warning, WCOFS observation assimilation and NOS assessment definitions. This is a retrospective write-up of previously available outcomes, not a preregistered new numerical assessment.

## Measured

The prospective contest's maximum Bay–Delta lead after successful publication is 17.47 hours. Bay temperature has 194 matched pairs at 11 stations; Bay salinity has only 16 at China Camp; coastal temperature has only 18 at Half Moon Bay buoy 46012.

The cruise audit covers 27 cruises, 743 casts and 36 stations from January 2025 through August 2026, with 711 usable surface/bed salinity contrasts. It checks raw NOAA nowcasts remapped through our layer code, before our station corrections.

Published coastal radar recovery contains 177,779 pairs at 652 cells across 334 historical valid-time hours. The radar measures surface flow; the published depth mean and surface view must be distinguished. This is not a 334-hour forecast verification.

## Results

Bay temperature RMSE is 0.354 °C versus raw source 0.925 and persistence 0.432 on the short prospective sample. China Camp salinity improves raw source 7.361 to 2.062 PSU, but persistence is better at 1.657. Half Moon Bay temperature is poor at 2.475 °C versus persistence 0.127; surface versus depth-mean representation needs checking before assigning cause.

The older demeaned tide checks give RMS error 0.070 m at Martinez and 0.084 m at Mallard Island, with 168 hourly steps each and zero best-lag at that resolution. Removing means prevents these from establishing absolute flood-level accuracy. Spatial salinity holdouts remain weak at Collinsville and Dumbarton: daily absolute residuals 11.55 and 7.14 PSU over 13 days.

Raw-remapped North Bay surface-minus-bed salinity has observed mean −2.89 PSU versus model −0.69, RMSE 4.95 and correlation −0.10. Central contrast RMSE is 3.87; South is better at 1.20, but South absolute surface/bed salinity RMSE remains 5.41/4.94 PSU. A uniform station correction cannot create missing stratification. NOAA still warns of North Bay salinity error after June 2025 from upstream boundary forcing.

Coastal surface-view vector RMSE is 0.237 m/s with complex-correlation magnitude 0.457. Point Reyes–Bodega performs better at 0.206 m/s; water around the Bay/coast join is 0.254 with approximately −40° veering, and beyond the shelf break is 0.279 with correlation 0.358. A correlation magnitude can conceal directional rotation. WCOFS assimilates HF radar, so these historical comparisons are not independent source-model holdouts.

The Bay crossing repair removed a 24.865 m/s numerical artifact where raw source speed was 0.151 m/s, and verifies small flow-matching errors. This is a numerical correctness gain, not observed current or salt-transport validation.

Native source horizons are 48 hours for SFBOFS and 72 for WCOFS. Afterwards current and level fields use archive-fitted extrapolation; temperature and salinity are held before correction/seam transformations. Bay views fall back to depth mean outside support; coastal view arrays are held before flow corrections. The actual Bay/coast wind path reads NWS forecasts and then relaxes to record-mean forcing; it does not yet consume the week-two GEFS added elsewhere.

## Physics

Retain the flow-interface and phase-accounting repairs. The model can move dissolved and floating parcels with appropriate different drift terms and transfer supported states between reaches, but that is not a coupled three-dimensional water/salt/heat solution. Bay/offshore sediment-bound transport is explicitly censored as unsupported. Wave drift is a bulk deep-water approximation. Neither these mechanisms nor source-model inheritance establish accurate offshore re-entry.

## Prediction

There is useful short-lead temperature evidence and limited tidal-shape evidence. There is no demonstrated general six-hour accuracy percentage, no independently validated local spill-return probability, and no verified 14-day forecast skill. Existing certainty curves are hand-selected display weights, not calibrated probabilities. Long-range output remains conditional exploration; short-range claims need stricter matched observation tests.

## Decision

Prioritize same-depth raw/remapped/final current comparisons at the Gate and offshore join, diagnose the Half Moon Bay temperature mismatch, and test North Bay freshwater/vertical salinity structure on independent wet and dry support. Then run a bounded dissolved-versus-floating inlet exit/return experiment and connect coherent extended weather to the actual Bay/coast consumers. Freeze each new experiment before scoring; this assessment itself ran no new experiment and changed no deployment.

## Limitations

The short contest's simple baselines were reconstructed from revised history; their original availability is not certified. Repeated issue/station pairs are not independent events, and the single-station salinity/coastal-temperature groups cannot represent their entire domains.

Cruise comparisons precede station corrections and use nearby source hours/nodes rather than exact station profiles. Some dates fall under NOAA's source salinity warning. Retained layer skill does not directly score the current final publication.

NOS central-frequency and outlier criteria cannot be inferred from an aggregate RMSE or complex correlation. The 2003 tidal-region navigation standard legitimately uses 7.7 C temperature; the 2020 Cook Inlet assessment uses 3 C. These dated, purpose-specific references are not universal ecology, exposure or fishing tolerances; no universal supersession is claimed.

No new local drifter/tracer dataset was acquired. PORTS current meters and CDIP directional spectra are public acquisition leads, with actual deployment/depth/time coverage still to verify. Material leaving the outer computational boundary has unknown later return unless an exterior solution represents it.

## Reproduction

The detailed audit links exact repository implementations and existing receipts, separates native forecast support from extension, and contains all regional radar and layer values. No new score calculation or heavy compute is required to reproduce this compilation.

Use tools/validation/matched_contest/results.json for the live code fingerprint 45209223a033 and matched support; coast-recovery.json for published cycle 20261204T1515Z; bay_layers/README.md and results.json for the raw-remapped cruise methodology and tables; snapshots/sf-bay-delta.json for the November 29 station/tide checks.

Official source URLs and standards checked on December 4 are linked in the detailed audit. Future experiments must archive their own source receipts, coverage, forecast issue times and immutable controls; this assessment does not replace those plans.

## Record history

- 2026-12-04 · Retrospective assessment requested after the river and Delta experiments. Existing numeric results were already known; this page records a new evidence synthesis and source audit, not a new preregistered run. No UI or production physics changed.
- 2026-12-04 · Preserved the previously published source evidence byte for byte before the nearshore repair changed the working implementation. This prevents later code edits from replacing the historical evidence; experiment measurements and decisions are unchanged.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.
- 2026-12-06 · Preserved the region configuration evidence byte for byte as published at 0947a502 before the river-handoff documentation update. This historical assessment continues to reference its original configuration; results and conclusions are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/20261204-bay-offshore-quality-assessment.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/20261204-bay-offshore-quality-assessment.json)

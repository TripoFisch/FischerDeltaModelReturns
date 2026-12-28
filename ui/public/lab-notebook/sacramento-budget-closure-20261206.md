# Public Natomas diversions found; Sacramento closure remains unresolved

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sacramento-budget-closure-20261206.html) · Rivers: connected storage and managed transfers · 2026-12-06 · completed

New public Natomas diversion records improve the source inventory, but incomplete November support, ambiguous clocks and meter anomalies prevent a new budget correction. The unchanged median-storage upper November deficit stays negative even in the prior adverse 5% measured-flow scenario.

## Question

Can actual managed-flow records or connected-storage geometry close the Sacramento gap on the exact original masks, and does joint measurement/storage sensitivity change that conclusion?

## Method

Frozen plan d0879c14fe634adc053ef0d8183610cfbba73890cbee0bbd7ec07853ff735c78 at 2026-12-06T02:30:12Z, before new joint results and source downloads; old deficits and initial public metadata search were already known.

Verified prior file hashes, exact interval arrays and mask hashes, covered seconds, station/sign mapping, upper signed boundary volumes and internal Verona cancellation.

Retained zero/p10/median/p90 mainstem-width cases and five prior 2/5/8/10/15% adverse measured-boundary scenarios. Translate each envelope by the unchanged storage gain; never apply a fitted correction.

Retrieved primary-provider Natomas SB88 PDFs, DWR/CDEC and RD1000/Sutter pages; preserved raw bytes, failures and source hashes. Inventoried hourly labels, duplicate/gap patterns, meter columns and missing tails without inventing a time zone or return hydrograph.

Inspected full Natomas field map and DWR historical high-water features. Require connected current storage geometry plus gauge datum ties before computing new storage.

## Measured

Five exact original masks and 100 upper measurement/geometry scenarios; all lower and whole-reach storage controls retained.

Public source availability, PDF column/clock/support anomalies, missing CDEC values, topology risks and geometry eligibility.

## Results

November transfer retains 246 covered hours and -57.567831 m3/s (-50.982071 million m3) upper residual after median mainstem storage. Its adverse 5% scenario is -89.145094 to -25.990568 m3/s; conditional common adverse fraction required to include zero is 9.115%, versus 11.012% without storage.

All four November-transfer storage cases remain negative through the 8% scenario. At 10%, zero enters p10/median/p90 cases, but not zero storage. These are deterministic scenarios, not documented gauge errors or total uncertainty bounds.

All five masks reproduced and internal cancellation is within 7.45e-9 m3. Every lower median case worsens; April storm worsens both reaches. No gain or harm was removed.

Actual 2026 Natomas diversion rows found: Riverside 7,884; Pritchard 7,874; Sankey 7,879. All end November 25, before the December 1 mask boundary. Elkhorn source remains 2023.

All three 2026 files exhibit daylight-saving-like skipped/repeated labels without explicit timezone metadata. Extra duplicates and gaps remain. Riverside's AC/FT totalizer is constant 1142.46 despite varying CFS. No raw diversion became an assumed return.

All four fresh SBC/RCO responses reproduce prior hashes: 254 missing rows. DWR supplied 135 historical Sutter high-water features, but no current connected stage-volume/datum package. Bathymetry timeout and capped historical-report failure retained.

Nine focused tests passed locally and on compute. Numerical job used 0.025541 process CPU seconds; 100% CPU, 5 GiB, zero-swap and one-thread limits in the shared research slice. No production change or deployment.

## Physics

Retain the simultaneous expanded control volume and subtract measured mainstem storage gains. Withdrawals, returns and internal transfers require distinct topology. Public diversion is not observed return; historical high-water points do not establish connected hypsometry or current gauge-zero ties.

## Prediction

No predictive gain or independent event score. The five historical masks were previously examined. The fixed October candidate was gated because no eligible new return/storage package was established, and annual source exposure is disclosed.

## Decision

Keep all old controls and event harms. Seek meter locations, clock/averaging semantics, corrected totalizers, a complete November tail and actual drainage return/gate records before adding managed flux. No production parameter or elevation metadata changed.

## Limitations

Old gauge-width quantiles are not surveyed reach-wide geometry or statistical bounds; Sutter, bank, floodplain and tributary storage remain omitted.

Measurement scenarios do not quantify actual rating errors or unknown storage/flux uncertainty. Crossing zero is not causal attribution.

Raw Natomas files lack complete November coverage, documented clocks/averaging and established meter-to-control-volume mapping. A shared Pritchard Lake name does not equate RD1000 return pumps with Natomas diversion meters.

Fixed October candidate was not scored. Its dates occur in the annual Natomas files; any future independent test must disclose this exposure and use an unexamined eligible event.

Search was bounded to retrieved public sources. Failure to establish a return record is not proof that no operation occurred. Large originals and partial failures remain on compute/private local storage, with hashes and compact public derivatives.

## Reproduction

python tools/validation/sacramento_budget_closure/run.py tools/validation NEW_OUTPUT

python python/tests/test_sacramento_budget_closure.py

Compute root /srv/fdmr-compute/research/sacramento-budget-20261206u; compact source archive and initial executed snapshot in the experiment folder.

## Record history

- 2026-12-06 · Protocol frozen before new joint outcomes and downloads. Public Natomas operations discovered; eligibility gates and all historical harms retained. No production correction or independent skill claim.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sacramento-budget-closure-20261206.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sacramento-budget-closure-20261206.json)

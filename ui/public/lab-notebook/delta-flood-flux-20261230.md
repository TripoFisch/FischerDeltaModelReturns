# Does a dry floodplain accept all the water the river sends?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-flux-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Fixed a loss of water between the river and a dry or shallow floodplain. The model now delivers the agreed discharge through plain openings even when the receiving water is under one centimetre deep.

## Question

Can an externally specified discharge disappear when an open boundary cell has less than one centimetre of water?

## Method

Reproduce prescribed flows in the unchanged Rust core and the river coupling. Test a conservative boundary-flux repair with water, dye, outflow, still-water and laboratory controls.

## Measured

Compare the agreed transfer with integrated boundary volume and storage on dry, shallow, mixed and wet faces for both solvers. Check the earlier flume suite and broader code regressions.

## Results

In the dry semi-implicit example a river level 15 cm above the bed produced a predicted transfer of 0.438 m³ in one second. The original discharge step delivered zero. The corrected basin took all 0.438 m³.

Of 100 prescribed or stage-driven checks, 46 missed the available transfer by more than 0.00000001 m³ before the fix and none afterward. The mixed 5 mm and 20 mm opening previously lost one fifth of the specified flow. The deep, bank and stage controls retained their transfers.

The coupled prediction and storage test failed on the old code and passed on the new one. All 48 laboratory comparisons retained wet label and arrival scores. The largest change in mean depth error was under 0.005 mm.

All 146 standard math tests passed. The all-feature run passed 205 and skipped three exporters. A fresh Python extension passed 512 regression tests.

## Physics

Prescribed flux now enters the volume ledger directly. Shallow water participates in the depth weights. An entirely dry opening receives water on the lowest faces. The momentum threshold still bounds velocity and a cell cannot release more water than it holds.

## Prediction

This establishes water balance for the tested transfers. Neither the frequency of the defect in historical Delta runs nor a reduction in field errors has been established.

## Decision

Retain the opening repair and three regression tests in the local release candidate. Leave the pressure-driven law, banks and choice of momentum scheme unchanged.

## Limitations

The flume measurements are sampled water levels in three clear-water releases. The synthetic tests check numerical accounting. Neither measures a change in field forecast accuracy or the effect on New Hope.

The lowest entry elevation is an assumption about an unresolved wetting path. Requests to withdraw more water than is stored still need reconciliation by the surrounding network.

## Reproduction

Run the comparison guide from the repository root. The checks read committed evidence without native dependencies. Replaying both versions requires the pinned laboratory inputs and historical Rust source.

## Record history

- 2026-12-30 · Registered before evaluation.
- 2026-12-30 · Retain the opening repair and three regression tests in the local release candidate. Leave the pressure-driven law, banks and choice of momentum scheme unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-flux-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-flux-20261230.json)

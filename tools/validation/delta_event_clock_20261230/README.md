# What the map misses between Delta records

The [previous controlled test](../delta_series_samples_20261230/README.md) showed that a release could reach the wrong arm of a fork if the current changed during its trip. Here the question is how often this matters on a full Delta water history. We also found a separate mismatch in the accounting of water pumped from Clifton Court.

These are three **development replays**. Their five-minute hydraulic solutions are the reference for timing. This is not a comparison to real water levels, a forecast score or a DSM2 win. No archived forcing, public forecast or default changed.

## Water moving between reports

Use only complete UTC quarter hours after the issue on October 18, November 2 and November 19. The cases cover 1,344, 1,344 and 1,328 quarter hours. All have 553 channels and ten pools. Both attached flooded areas have zero face exchange here, so these tests do not establish when a floodplain wets. The [source check](archive.py) requires exact agreement with the previously [recorded water fingerprints](../delta_mud_clock_20261230/report.json). Each case also passes 7,742 channel-end comparisons through the actual day writer and binary reader.

The [network accounting](system.py) counts each channel end, pool opening, external transfer and internal face once. Flows point away from a junction into a store. External sources reverse sign at junctions. A direct withdrawal from a pool contributes only to storage. We keep the original external columns separate even where the writer combines them. We omit connections that stay exactly zero, and exclude the open water-level boundary from junction closure. Sampled channel flows are the selected records interpolated to the three five-minute midpoints. That integrates the straight lines used by the reader. We do not claim to reproduce the map's particle motion, external-field rounding or browser frame timing.

Net passage is the signed volume over each quarter hour. Gross passage counts both directions positively. The [comparison](trial.py) sums absolute differences over faces and quarters. A parcel can pass many faces, so this sum is not a volume lost from the Delta. Across the three histories, absolute signed passage error on channel ends equals **1.81% of gross channel passage**. The stored means alone restore signed volume but miss 0.076% of gross passage. They cannot show both directions in one interval.

## A local clock with two checks

Currents changed sign, started or stopped on only 146,800 of 8,325,184 active face intervals. Yet at least one changed on every one of the 4,016 quarter hours. Even with a 0.01 cubic metre per second size screen, 3,995 quarters had a change. A universal clock therefore kept every five-minute row. A separate clock per face kept much less but made the largest junction discrepancy exceed 1,083 cubic metres per second. Preserving time detail for all connections at the same junction removed that problem. Flow in a channel and its water level could still disagree inside the quarter.

The [registered alternatives](protocol.md) keep all three records at a junction when any of its connections changes sign. Elsewhere, one value holds the mean of all three. The storage check compares reconstructed water at each five-minute point with the reference, separating the original residual from the added difference. A guard restores all connected endpoints whenever added error exceeds the chosen fraction of true storage, with a floor of one billionth of a cubic metre. Repeat until every affected neighbor also passes. A second check restores detail when the distribution of outgoing flow changes by over one percentage point in total variation distance. Waiting when no exit flows counts as a separate outcome. This measures outgoing volume shares, without measuring parcel arrival or capture.

At a 0.1% storage limit, the two checks together kept **56.1–56.8%** of active transfer values. They retained every flow sign, held storage distortion under 0.1% and kept the largest share change under one percentage point. No case exceeded its original peak junction residual. There were small changes in the residual at individual times, up to 0.002 cubic metres per second. Endpoint storage itself can already be imperfect. This is a selection experiment with full access to solver water. The count excludes clocks, masks, storage, encoding and indices. Actual file savings and behavior after reconstruction still need testing.

## Why water in Clifton Court appeared to disappear

The [pool checks](pools.py) used the original five-minute values. Each recorded change in storage should equal the water through the openings and direct external transfers, multiplied by elapsed time. We bound roundoff by half the larger adjacent spacing of each stored 32-bit number, including both volumes and every flow with its duration. This bound concerns storage precision alone. A discrepancy outside it can still come from earlier calculations.

Clifton Court was the only pool with direct external flows in these histories. In the largest October discrepancy the opening was closed. Direct external flow changed from about −30.03 to −2.28 cubic metres per second. The pool actually changed by the equivalent of −13.38 cubic metres per second. The difference is consistent with the [driver's weighting](../../../python/fdmr_plugins/dsm2/driver.py) of 40% earlier and 60% later water. The driver keeps the instantaneous columns for the [tidefile](../../../python/fdmr_plugins/dsm2/tidefile.py). The general [water conversion](../../../python/fdmr_plugins/transport/state.py) treats a direct supply to a pool as an already prepared end parameter. Those contracts matter.

The [follow-up](forcing.py) tests the existing driver default on all three modeled water histories, with equal, reversed and end-only weights as controls. Peak errors of 3,330, 3,919 and 21 cubic metres fell to roughly two cubic metres, inside the rounding envelope at every step. No alternate weight matched all three. This identifies a candidate repair at the interface. It does not authorize smoothing every pool series, changing tidefile inputs, or applying a weight twice. Divided solver steps and other drivers need explicit controls. Smaller residuals at Tule Red and Yolo Flyway have a different origin.

## Reproduction

[All timing results](results.txt) and settings for [October 18](10-18.json), [November 2](11-02.json) and [November 19](11-19.json) are saved with the [pool audit](pools.json), [weight comparison](forcing.json) and the [two](pools.md) [registrations](forcing.md). The [checks](checks.py) run with standard Python. The full rerun requires NumPy, SciPy, the source model, its rebuilt native extension and the trusted original development cache. No raw cache is distributed. Use only locally trusted pickle files that also match the checksums.

```sh
D=tools/validation/delta_event_clock_20261230
python -I "$D/checks.py"
scratch=$(mktemp -d)
export PYTHONPATH="python:$PYTHONPATH"
for day in 10-18 11-02 11-19; do python "$D/trial.py" "$INPUT" "$scratch" "$day"; done
for study in pools forcing; do python "$D/$study.py" "$INPUT" "$scratch/$study.json"; done
for file in 10-18 11-02 11-19 pools forcing; do cmp "$D/$file.json" "$scratch/$file.json"; done
python -I "$D/checks.py" "$scratch"
```

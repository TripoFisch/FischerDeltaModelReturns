# Is the apparent thirty-metre water level error at Freeport a difference in height references?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-stage-reference-20261231.html) · Forecast verification · 2026-12-31 · completed

The published Freeport gauge conversion explains almost all of the apparent thirty-metre discrepancy. Under that conversion, historical Sturgeon and DSM2 water-level errors differ by less than a millimetre. Both network changes that looked better with an estimated offset lost at Freeport.

## Question

After applying the published gauge zero and datum change to Freeport, do the historical network alternatives still improve absolute stage?

## Method

Use the existing paired historical moments in fork-stage-offsets-20261231 without requesting observations or replaying any solver. The 2026 model configuration states NAVD88 for the Delta. The USGS 2009 station report for 11447650 gives a gauge zero 100 feet below NGVD29. Section 3.1.1.2 of the Delta Conveyance Design and Construction Authority intake sizing memorandum gives the FPT conversion as subtraction of 100 feet followed by addition of 2.477 feet. Apply that fixed reference change, with 0.3048 m per foot, to the observations once. Treat this as conditional on the historical record preserving the reported local gauge zero. Preserve every original record. Keep SDC on NAVD88 as a negative control according to the same document. Never extrapolate this offset to Ryer Ferry or any other station.

Compare the original errors, the gauge-zero-only sensitivity, the full published conversion and the earlier Sturgeon-trained correction separately for Sturgeon, DSM2, the split and the linked network. Include the supply alternatives for diagnosis. Calculate corrected RMS error and mean residual directly from paired moments, retaining the launch-based and week controls. Verify the sign of the formula with a manufactured example, reject unknown station references and compare corrected means against the independently tabulated launch means. Reconcile the earlier training correction. Keep the original windows and report all later starts, then every leave-one-launch-out result. Do not subtract another local bias.

Require the external conversion to leave less than one metre of Freeport RMS error in both earlier and later blocks. For an alternative to improve the diagnostic require lower later Freeport RMS error than Sturgeon and DSM2 under the full published conversion with no omitted launch and with each launch omitted in turn. Report the change in ranking under the unconverted and trained comparisons. No operations change without source-specific confirmation of the actual station datum for these 2026 samples.

## Measured

Signed observed height correction, corrected means and RMS errors in metres by launch group and omission, sensitivity to gauge reference.

## Results

The model uses NAVD88. Applying the published adjustment of −29.7250104 m to the earlier gauge heights cut the Sturgeon RMS discrepancy to 11.94 cm on 2,672 earlier observations and 22.39 cm on 5,306 later observations. The later mean residual remained −9.37 cm.

On the later pairs DSM2 scored 22.38 cm, the split 22.54 and the linked network 23.02. The split and linked network both lost against the better control on the combined sample and when any later launch was withheld.

Removing only 100 feet gave the opposite ranking. A correction fitted from earlier readings also favored the two network alternatives on the combined sample. All three supply changes improved this single-site diagnostic but failed earlier transfer checks.

The SDC negative control retained all 126 original RMS values. Two synthetic tests passed and both result tables reproduced byte for byte.

## Physics

A local gauge height can use a zero far below the geodetic reference surface. Removing that difference and then adding another fitted offset would erase a potentially real water-level error. No stage correction is inferred for other gauges.

## Prediction

Use the published station conversion as a conditional diagnostic. A horizontal station match alone cannot verify whether a feed already applied part of the vertical conversion.

## Decision

Hold the network and supply changes. Require a dated source-specific vertical reference for absolute stage, keep tide shape separate and leave the raw gauge record intact.

## Limitations

Earlier offsets were seen before the station references were researched. The original receipt does not independently attest the elevation datum of each measured value.

The engineering memorandum and the USGS report precede these launches. The model and gauge can have different physical locations and methods of reporting stage.

## Reproduction

Review the two independent source documents and run vertical_ref.py as described in README.md on the paired moments of the earlier study.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Hold the network and supply changes. Require a dated source-specific vertical reference for absolute stage, keep tide shape separate and leave the raw gauge record intact.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-stage-reference-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-stage-reference-20261231.json)

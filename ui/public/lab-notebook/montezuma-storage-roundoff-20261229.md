# Was water lost in the shallow slough or in the numbers written to the tracer?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-storage-roundoff-20261229.html) · Suisun Marsh · 2026-12-29 · completed

The apparent local water imbalance was introduced while saving volumes to single precision. The replayed native solver itself met the original continuity threshold.

## Question

Can finite recording precision account for a local water-budget miss after replacing the surveyed low sections?

## Method

Keep exact single-reach states and every accepted substep. Independently vary the recorded flow and water-volume precision in the ledger after the run.

## Measured

Exact control recovery, absolute and signed continuity, per-step peaks, cumulative throughput and paired stage and conductivity.

## Results

All three October 3 replays reproduced the stored water histories, commands, effective withdrawals, concentrations and network checks exactly. The original calculation had two subdivided intervals, the direct bank case four and the four-trough case none. Every accepted substep entered the flow ledger.

With both fields at native precision the sum of absolute residuals was 0.000085, 0.000029 and 0.000043 parts per million of channel traffic. The signed totals were under 0.00034 m³. Packing both fields reproduced 1.300504, 1.334211 and 1.346306 ppm, matching the prior failures.

Restoring only full-precision storage brought the residuals to 0.01695, 0.01678 and 0.01690 ppm. This removed 98.70% to 98.75% of the apparent excess. Restoring only flow removed at most 0.031%. These separate effects need not sum to 100%.

The forensic pressure and concentration response is retained alongside every original failed ledger. The new numerical result does not change the storage experiment’s stop or make its survey coverage complete.

## Physics

Rounding consecutive stored volumes created largely canceling differences. Summing their absolute values over thousands of steps is sensitive to the saved representation. This proves the numerical attribution on the three tested histories only.

## Prediction

Predictions were deliberately identical. The investigation does not establish new field skill.

## Decision

Use the native integrated volume and accepted substep-weighted flow for strict local conservation audits. Preserve the packed diagnostic as a separate check and retain all earlier failures.

## Limitations

A successful numerical explanation does not retroactively validate a failed storage treatment. The original threshold remains unchanged.

## Reproduction

After the October 3 source and bank controls, run tp_precision.py oct03 zcontrol followed by zbank and ztrough with the same case argument. The driver reads channel 185 before the existing hydraulic packer and reconstructs that packer independently.

Run tp_precision.py diagnose oct03 bdirect btrough bwide bfriction for paired diagnostics on every previously rejected section.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · All original traces matched after adding the diagnostic, including every substep and both negative controls. No published setting was changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-storage-roundoff-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-storage-roundoff-20261229.json)

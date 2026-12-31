# Do longer tide files change the physics or the rounding?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tidal-field-precision-20261231.html) · Forecast verification · 2026-12-31 · completed

Seven tidal networks reproduced all the original shared model values exactly. Writing water fields with 32-bit precision eliminated their apparent changes. The Rhine had a real discrepancy at the end of the earlier run.

## Question

When the last partial UTC day becomes a whole day, can the same water be displayed without losing precision?

## Method

Use the complete set of before and after water and quality outputs from tidal-network-fortnight, including failed overlap checks. Run the same isolated controls and longer networks with the existing 32-bit floating field encoding for area, depth, level and salinity on both sides. Keep names, clocks, units and solver unchanged. Intercept the first write of each daily channel field to compare pre-encoding values bit for bit over the shared interval. Save no raw station observations. For all new samples require finite values, nonnegative area, depth and salt, and verify the longer run extends the correct timestamps. Repeat the 0.0001 absolute and relative gate on the decoded fields. Do not replace the prior results.

Compare each original quantized output to its floating counterpart, broken down into the original last UTC day and the earlier days. Record the total bytes for the extended control and for the floating alternative, and the exact response layout size for the existing compute protocol. Reject a physical change on the shared grid or a new invalid sample. Keep original handling of unused node volume and the diagnostic Richardson field. If precision fixes the overlap, prefer the supported representation only after operational support checks, including protocol sizing and viewer compatibility.

## Measured

Native and decoded overlap changes for each channel variable, duration, file bytes and protocol response size.

## Results

Seven regions had zero different native values over the common interval, and zero failed decoded tolerances after using 32-bit fields. No invalid new channel values were found.

The Rhine had 26 different native values and 24 outside the decoded tolerance. The last three salinity discrepancies on channel 60 were at the IJmuiden boundary, reaching 0.0051 psu. The downstream flow discrepancy was real. More precision alone could not fix it.

The eight extended sets of field files together grew from 20,623,992 bytes to 26,077,118. The largest numeric reply layout was 28,781,664 bytes on the Rhine, below the existing 48 MiB response budget before protocol overhead. Longer clock bounds still need a separate change.

## Physics

Changing a day's extrema changes the scale of its 16-bit integer encoding. That explains apparent changes on seven identical overlapping trajectories. A physical difference at the end of the Rhine trajectory survives the encoding change.

## Prediction

The experiment checks representation and timing, not agreement with the future.

## Decision

Retain floating water fields for the next private test. Preserve the provider's original short endpoint on every branch. No change to verification scores.

## Limitations

The final UTC day of the short forecast has different extrema from the longer day. File compression can therefore change a decoded value even if the underlying simulated result does not change.

## Reproduction

Run precision.py on Bay with the private tidal-network-fortnight directory, a region name and a new label. It reads the first trial outputs under attempt2. The study counts numeric layout bytes using the installed worker definition.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Seven unchanged prefixes. The Rhine needs a separate timing correction.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tidal-field-precision-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tidal-field-precision-20261231.json)

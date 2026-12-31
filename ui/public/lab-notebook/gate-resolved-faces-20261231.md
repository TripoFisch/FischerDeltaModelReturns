# Should the Golden Gate keep its original water transport and separate depths?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/gate-resolved-faces-20261231.html) · Bay and coastal interfaces · 2026-12-31 · completed

The Golden Gate loses much more current when we average across the channel than when we average through depth. Keeping the source grid’s water transfers sharply improves the local volume check. A separate Delta edge still has two possible directions, so this remains a research result.

## Question

Can integrated currents on actual source-grid segments reduce local volume errors without worsening the wider Bay, and does one depth mean represent both outgoing and incoming water?

## Method

Reconstruct the archived Bay input at each of 14 hours from the same NOAA forecast. The 04:45 UTC issue became available at 06:37:35 UTC on 31 December 2026. Verify every remapped array from 07:00 through 20:00. Use all 13 consecutive intervals and 20 vertical layers. Preserve the four available salinity and temperature profiles separately.

Compare the archived velocity average, averaging water transport first, direct integration on the original segments and a continuous reconstruction on fine vertices. Use the exact intersection of the source and retained meshes. Partition the Golden Gate into a deep central passage and two shallower sides.

Recover a single transfer on each shared edge from the original grid’s vertex control volumes. Test the local map axes, keep the depth and current on the same support, and limit corrections where the original directions agree. Check the reconstructed transport against independent polygon intersections. Revisit the 916 cells that cross a source boundary on their actual wet footprint.

Try common layer shifts, frozen interpolation, individual limits and constrained depth distributions. At the one remaining location, test fixed and adjustable means, retained layer budgets, full-speed requirements and independent estimates from the two adjacent cells.

## Measured

A volume check asks whether water entering and leaving a cell matches how much it fills. Divide the discrepancy by cell area to express it as metres of water depth per hour. Report the root mean square weighted by area, together with the signed transfer and direction at every supported opening.

Compare signed and gross water transport and the surface-to-bed current difference. Isolate the part of salt and temperature transfer that comes from currents varying with depth. Check active directions where both normal speeds exceed 0.10 m/s.

## Results

The middle passage averages 88.24 m deep. In the original map axes, averaging the source velocities reduced peak outflow there from 79,587 to 54,091 m³/s. Forcing that peak back by circulation preserved the water budget but moved substantial error to the southern shoulder.

On the same five fully covered Gate cells, the original volume discrepancy was 133.60 m/h. Integrating the original elements reduced it to 17.59. A continuous fine-vertex method gave 8.44. Rotating to the verified local axes and limiting a shared transfer at each vertex reduced it to 1.58. The wider exterior and interior also improved, from 5.59 to 0.086 and from 5.99 to 0.427 m/h. With these axes the deep passage retained 77,930 of 79,868 m³/s at peak outflow.

Clipping to the original water footprint recovered all 916 partial cells and the sixth Gate neighbor. This gave 1.59 m/h across the six cells. Treating every probable bank as a wall worsened the wider interior result.

One depth mean retained the signed water transport and lost only 0.00293% of gross transport in the central passage. The surface and bed currents still differed by 0.320 m/s RMS. Over four profiles the deep passage’s velocity and salinity variation together accounted for 296 PSU·m³/s RMS in the projected source. Keep separate depths for current and tracer work.

The limiter prevented active reversals on agreeing depth-mean traces. Across the four layered checks, 23 of 1,203,032 half-edge means needed a small adjustment. Six of 1,352,560 supported coarse layer comparisons still pointed the other way. All six were on one edge near the Delta cut, where the original neighbors disagree in 12 of 20 layers. Matching all six upper-layer speeds required changing the mean, which still pointed the opposite way. Neither neighbor’s other two velocities and water-level change confirmed a common direction.

## Physics

Keeping water transport on the original cross-section retains the deep current and improves the volume check. Agreement of a projected average can still hide an opposite direction at a particular depth.

## Prediction

Forecast skill is unmeasured. This experiment compares fields before and after mapping to a smaller grid.

## Decision

Retain the bounded construction as a research candidate. Resolve the Delta handoff with independent section data or original time-integrated face transfers before changing the model. Keep all issued forecasts unchanged.

## Limitations

One source forecast and four property profiles provide a numerical comparison only. No independent current, salinity or temperature measurement was used. The 13-hour sequence cannot establish performance over a season or a 14-day forecast.

The original fine-grid time-step fluxes are unavailable. The reconstruction preserves its estimated vertex budgets. It can still move substantial water within an individual control volume. The largest sector adjustment was 32,876 m³/s. At 38 of 236,698 supported coarse edge-hours the depth-mean speed change exceeded the registered tolerance. None was a Gate opening.

The two numerical meshes disagree over 7.10 km². The exposed edges and provisional bank roles need independent boundary information. They do not identify real land or a measured water loss.

## Reproduction

See the study guide for frozen input identities, schemas, scripts and all registered alternatives. Run manufacture.py for the 13 synthetic checks and verify.py for an offline check of the 12 evidence reports. Both use only study files once dependencies are installed.

For a numerical reproduction use the original 01:15 geometry, the 04:45 archived source and mesh and the specified NOAA files. The bounded retriever uses 307,729,467 bytes. Repeating all 12 reports on the original inputs produced byte-identical results.

## Record history

- 2026-12-31 · Registered the independent resolved-face and layer experiment at 2026-12-31T10:03:24+00:00.
- 2026-12-31 · Verified the support before evaluating the raw transport. Registered comparing every Gate edge because the cross-section has just three coarse openings at 2026-12-31T10:08:42+00:00.
- 2026-12-31 · After the common-area comparison, registered axis, discharge constraint and fine dual alternatives at 2026-12-31T10:13:00+00:00.
- 2026-12-31 · Registered local failures, source-area verification, shoreline clipping and layered transfer after the median study at 2026-12-31T10:16:53+00:00.
- 2026-12-31 · After finding 69 active direction failures, registered closed shores, opposing-trace limits and constrained circulation at 2026-12-31T10:19:59+00:00.
- 2026-12-31 · After the depth-mean limits cleared the reversal checks, registered independent layer bounds and two methods that hold the same total at 2026-12-31T10:23:23+00:00.
- 2026-12-31 · Registered the six remaining coarse layer reversals before trying circulation and bounded alternatives at 2026-12-31T10:25:59+00:00.
- 2026-12-31 · After the minimum sign repair, registered a stronger requirement that the current actually keep moving and a distinct diagonal transfer at 2026-12-31T10:28:24+00:00.
- 2026-12-31 · The failed face is exactly on a shared source edge. Registered an independent level-change check before inferring its scale at 2026-12-31T10:29:15+00:00.
- 2026-12-31 · Completed the registered studies. Kept the volume improvement, local reversals, infeasible constraints and boundary uncertainty in the evidence. Repeated all twelve numerical reports.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/gate-resolved-faces-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/gate-resolved-faces-20261231.json)

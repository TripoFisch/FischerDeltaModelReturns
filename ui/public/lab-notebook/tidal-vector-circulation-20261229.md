# Can the twice-daily tide and daily tide create a transverse force together?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tidal-vector-circulation-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Separating daily and twice-daily turns cut the later group’s velocity error to 7.21 cm/s and kept more of the original precision.

## Question

The circular part of a tide may change direction during a fortnight. Does separating the rotation by tidal band help?

## Method

Instead of instantaneous turn area, form a signed complex product from the determinant of the fitted daily and twice-daily tidal components and use its real and imaginary parts as extra basis columns. Compare this basis on its own and alongside the single rotating force. Require rotation invariance.

## Measured

Reproduce all primary unweighted and shared slack two-clock scores before comparing. Primary reference is the shared slack forecast. To advance require lower mean paired 14-day RMS error, no worse last day and both directional missed-turn penalties, no single instrument over 5% worse, no fewer correct signed oppositions and no additional false alarms at 2 cm/s, separately in the original 14 and the later six. Show holding where available. Repeat on primary depth series only. Report changes to full vector error against the component-wise fit, sensitivity at 1 and 4 cm/s, adjacent support. Do not promote on development data.

## Results

Using the signed product between the two bands, the earlier group improved from 10.076 to 9.786 cm/s and the six later instruments from 7.384 to 7.212 cm/s. One of 20 instruments did worse, none by more than 5%.

The later group recovered 296 of 1,048 opposing readings with 217 false calls. The old fit gave 277 with 203 false. The earlier group gained 40 correct calls and 11 false alarms.

Combining the signed band product and the first rotating force improved all 20 velocity estimates. It raised later false alarms to 262. The two new methods both worsened the later ebb penalty.

## Physics

Time variation of the two directions contains usable information within a fortnight. It does not identify a unique cause for individual reversals.

## Prediction

The simpler interaction fit offers a better balance between correct detections and false alarms than the two-term acceleration method in this development set. It still failed the gate.

## Decision

Carry the separate-band estimate into a sealed velocity test alongside the competing forms. No change to issued forecasts.

## Limitations

Development only. Reuse the same 20 opened NOAA survey clocks in cadence, current-transfer and projected-tide. Use 28 days preceding each issue to predict 14 days. Recover both components before averaging the same supported depth bins, no invented cross-channel current at USGS or the 27 seasonal issues without equivalent input. No DSM2 match for these vectors. Hold targets out of fits, no weather beyond issue, no new survey targets. This predicts sampled currents, not a water or salt balance. Opposing layers refer to different signs along the documented flood axis. Sensor rotation, missed bins and low speeds matter.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tidal-vector-circulation-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tidal-vector-circulation-20261229.json)

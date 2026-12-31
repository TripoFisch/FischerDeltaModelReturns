# Where does the tidal motion on the Miner Slough path go wrong?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/fork-downstream-20261231.html) · Whole-system quality assessment · 2026-12-31 · completed

In October the measured 12.42-hour flow swing at Miner Slough was more than ten times the swing at Sutter. Sturgeon gave a ratio of 1.44 and DSM2 gave 1.59. The missing downstream tide is large enough to demand a geometry check.

## Question

Can real stations downstream distinguish a wrong tide arriving at Miner Slough from a bad flow split at the Sutter entrance?

## Method

Map public stations MIR, RYF and SGG to directed channels 390, 398 and 401, rejecting alternative arms within a channel width. Their distances to the axes are 16, 65 and 16 m. At every open date require the larger original DSM2 archive to reproduce both flow and level at both ends of all 18 earlier channels at 4,033 five-minute steps. Save the new model projections before checking observed errors.

Use clean quarter hours from the three public instruments. Check signs through measured current and relative level versus the downstream gauge before comparing the model. Separate samples of the lunar and solar semidiurnal and two diurnal tides jointly with a mean and trend. Score both the projected position and the channel center.

## Measured

Root mean square discharge error against the gauge, water level error after removing the mean offset in each period, and the amplitude and timing of the 12.4206-hour current. Retain the same observation times for every comparison.

## Results

On 4,022 paired readings at Miner, Sturgeon scored 77.76 m³/s RMS discharge error and DSM2 78.99. The midpoint sensitivity scored 79.83 and 81.02. The centered level errors at the station were about 8.9 and 8.8 cm.

The main semidiurnal amplitude at Miner was 59.8 m³/s in September, 193.2 in October and 174.3 in November. Sturgeon calculated 66.5, 81.1 and 84.0 while DSM2 gave 63.8, 78.5 and 83.0. At the inlet in October measured amplitude was 17.9 while Sturgeon had 56.2 and DSM2 49.5.

On common November times the measured Miner-to-Sutter amplitude ratio was 10.07, against 1.28 and 1.34. The Miner crest preceded Sutter by 1.59 hours, compared with 0.78 and 0.80.

At Cache Slough above Ryer Island Ferry the paired discharge error was 490.40 m³/s for Sturgeon and 471.48 for DSM2 across 4,024 readings. Sturgeon was about half an hour early in October and November. At Shag Slough both models predicted an October amplitude near 9.4 m³/s against 122.0. Its 639 September quarters were excluded.

## Physics

Both models carry too much of the tidal swing inland and too little into the lower branch in October and November. The change across dates points to a new flow path, storage or measurement change as possibilities.

## Prediction

The result is a new direct comparison using the exact benchmark water fields. Sturgeon did slightly better at Miner but missed most of its increased oscillation. No new forecast was issued.

## Decision

Retain these three station checks. Investigate the independently documented restoration at Prospect Island before changing pressure losses at the inlet.

## Limitations

Reference correction, 31 December 2026. Where this study compares the 553-channel Sturgeon replay with older DSM2 channel values, the September 3, October 3 and November 2 starts use different input archives. Sturgeon used nov19-frozen and the older reference used frozen-20261204. The station times match, but those comparisons cannot establish which solver wins on common inputs. Within-Sturgeon changes and direct comparisons to gauges are unaffected.

The three replays are conditional development checks. The earlier Sturgeon variant retained only 18 channels and lacks the three new stations. This cannot establish a 14-day live forecast improvement.

Short windows imperfectly separate closely spaced frequencies. Positions and the linear interpolation of endpoint measurements have uncertainty. The sign test uses measured pressure differences along paths with side branches. Neither an independently surveyed meter orientation nor an independent second flow measurement is available.

## Reproduction

Use the same environment as fork_inflow_20261231 and add fork_network_20261231 and fork_downstream_20261231. Preserve the original six source pages in SOURCE, the geometry extract.zip, the dated network archives, and the unchanged v8.5.1 hist_fc_mss.h5.

Run get_downstream.py SOURCE, down_project.py SOURCE GEOMETRY_ZIP TIDEFILE OUT, direction.py SOURCE OUT and grade_downstream.py SOURCE OUT FORKS METER. The physical direction check precedes the error score. The original DSM2 channel and level bytes are checked by down_project.py. Tables use only fully paired quarters.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Before scoring, identified exact mapped arms and registered a check on sign using observed pressure differences.
- 2026-12-31 · Retain these three station checks. Investigate the independently documented restoration at Prospect Island before changing pressure losses at the inlet.
- 2026-12-31 · Audited the input provenance in fork_project.py and qualified the inherited historical DSM2 reference. Original measurements and decisions are preserved.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/fork-downstream-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/fork-downstream-20261231.json)

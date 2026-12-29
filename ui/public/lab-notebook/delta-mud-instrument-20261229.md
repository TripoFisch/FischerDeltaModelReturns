# Does a persistent western salt bias show up outside the six original scoring intervals?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-instrument-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The two marsh records provide complete quarter-hour timestamps and consistent hourly measurements in the extra fortnight.

## Question

The smallest daily discrepancy during a week reduced both western errors on the known calendar. Can an additional measured interval falsify that improvement?

## Method

Obtain only public CDEC sensor 100 quarter-hour and hourly series for SNC and CYG. Separate the seven-day earlier readings and the subsequent evaluation. Apply the registered prior screening and reject future samples. Freeze source clocks, locations, received checksums and all prediction identities before scoring. Inspect telemetry agreement, spikes and held reading. No calibration or location choice from the later series.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. The 17 recovered November sites and both mapped locations of two extra marsh sites are additional vetoes. Report any entry exceeding 5%.

## Results

Each CDEC series has 1,344 target quarter-hours and 336 target hourly timestamps plus its own issue reading. The preissue and verification requests agree on 3,939 µS/cm at Sunrise and 10,917 at Cygnus at the issue.

Screening removed thirteen quarter-hour points and fifteen hourly points at Sunrise, one quarter-hour point and two hourly points at Cygnus. The 315 common screened hours at Sunrise and 334 at Cygnus agree exactly.

Before scoring, the seven-day minimum discrepancies from earlier data at the agency positions were +1,321 and +6,408 µS/cm respectively. The new issue clock and hashes were frozen separately.

## Physics

Both feeds can repeat measurements from the same sonde. Timestamp agreement does not establish the meter calibration or depth.

## Prediction

Record availability is high. The flagged details remain in the raw sensitivity analysis.

## Decision

Accept both as eligible for paired tests. Keep the instrument, position and raw-data sensitivity checks.

## Limitations

The test uses one additional historical launch. Scores are station RMS errors in µS/cm. Future external conditions are reconstructed. There is no prospective forecast, unobserved year or direct DSM2 QUAL match on this date.

The September 18 verification interval is separate from the original six scored intervals. Published earlier model results exist. Its initialization overlaps the September 3 verification period. This tests transfer to a different launch. It is neither a prospective test nor a new independent validation year. All other holdouts remain closed.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-instrument-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-mud-instrument-20261229.json)

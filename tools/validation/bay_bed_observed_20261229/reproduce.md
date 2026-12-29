# How to reproduce the profile experiments

All work was registered and executed on December 29, 2026 using the archived source revision `ff65dbf725efdc0de619ea33758be256a3dae82b`. No production state or external forecast was opened. The scripts are research calculations in a separate folder. The numeric experiments used a single CPU on the local compute guest with a 2 GiB hard limit, Python 3.13.5, NumPy 2.5.5 and Ruff 0.17.6.

## Check public evidence without downloads

From a clean checkout run `python -B quickcheck.py` in this directory. This uses the Python standard library, checks LF-normalized method checksums and independently recomputes both reported lead signs, coverage gates, paired timing, velocity errors from the daily summaries and the final pooled comparisons. See [the recorded output](checks.txt). The compact event rows in [slack.json](slack.json) and [independent.json](independent.json) contain minutes from the printed start to the depth-mean reversal, then the bottom and top offsets from that event. They are rounded to four decimal places for verification. This precision is for arithmetic and does not imply sub-minute sensor accuracy.

## Data ownership and clocks

- NOAA National Ocean Service, Center for Operational Oceanographic Products and Services. [Historic survey list](https://opendap.co-ops.nos.noaa.gov/axis/webservices/surveycurrents/index.jsp), [retrieval rules](https://api.tidesandcurrents.noaa.gov/api/prod/), [response fields](https://api.tidesandcurrents.noaa.gov/api/prod/responseHelp.html), [public-domain notice](https://www.tidesandcurrents.noaa.gov/disclaimers.html). These are independent calculations and are not official NOAA products. Data accessed December 29, 2026. See [the actual URLs, response hashes, clocks and station metadata](support.json).
- Stumpner, P., and Violette, T., 2025, [Up-looking acoustic Doppler current profiler data from Suisun Bay and lower Sacramento River, CA from June 2021 to August 2023](https://doi.org/10.5066/P14QSDXY), USGS data release. The [agency record](https://www.usgs.gov/data/looking-acoustic-doppler-current-profiler-data-suisun-bay-and-lower-sacramento-river-ca-june) identifies CC0 1.0. Use the [metadata](https://www.sciencebase.gov/catalog/file/get/67883440d34e60ddd4de2c0c?name=Suisun%20Bay%20ADCP%20Data%202021-2023_metadata.xml) and [archive](https://www.sciencebase.gov/catalog/file/get/67883440d34e60ddd4de2c0c?name=Suisun%20Bay%20UL%20ADCP%20Data.zip) together. Publisher MD5 checked on the 309,993,759 byte ZIP. See [source index](inputs.json) for SHA-256 and contextual links. We preserve the supplied CM24, CM31 and TOL labels. The release lists multiple related NWIS stations. We did not infer exact instrument coincidence, attach a different measurement or use any salt or gate observation.
- The historical benchmark is [Burau, Simpson and Cheng, USGS WRI 92-4064](https://doi.org/10.3133/wri924064), based on profiles from 1988. The reported 20-minute harmonic offset is a check of magnitude. The experiment used no 1988 time series.
- The [NOAA constituent table](https://www.tidesandcurrents.noaa.gov/harcon.html?id=9415144) supplies standard astronomical angular rates. No station amplitudes or phase values were adopted.

NOAA requests used observed currents, bin 0 for all bins, GMT and metric, seven dates per request. For positive flood speed compute `0.01 s cos(d − heading)` using degrees. The corresponding perpendicular component uses the sine. One separate English-units request for Roe bin 1 on August 1 checks knots against all 240 metric speeds. The largest difference after conversion was 0.000263 m/s or less. Retain zero speed and reject missing or nonphysical values. The 6 m/s screening ceiling is a sanity check, not an instrument accuracy rating.

| NOAA site | Period in UTC | Location | Flood heading | Nominal bin centers, deepest to shallowest |
|---|---|---|---:|---:|
| SFB1323 | 2013-08-01 through 28 | Roe Island Channel | 100° | 8.81–0.79 m |
| SFB1319 | 2013-08-01 through 28 | Carquinez Strait | 103° | 12.74–3.75 m |
| SFB1324 | 2013-08-01 through 28 | Middle Point | 97° | 9.21–1.19 m |
| NYH1927 | 2019-09-01 through 28 | Hudson River Entrance | 10° | 13.99–0.98 m |

All four have upward-looking sensors and nominal one-metre spacing. The deployment lists the direction after the campaign. That is retrospective geometric information. Omit the shallowest bin to reduce surface risk. SFB1323 lacks one entire timestamp, which remains a gap. SFB1319 is on a 00:05 UTC start offset. SFB1324 includes a five-minute interval on August 26 from 01:30 to 01:35, then continues on that offset. Use the actual times, rather than inventing a six-minute sequence. The nominal history window for the first response fit uses six-minute weights. All derivative and crossing times use elapsed minutes.

The USGS file reports fixed Pacific standard time. Convert to UTC by adding eight hours throughout. The reported along-channel direction is downstream-positive, so negate that velocity for positive flood. The sign of the cross axis for a specific compass offset is less important here because both ±10° rotations are tested. Bin ranges begin 0.83–0.84 m above the instrument with 0.30 m increments. Require finite velocities, positive pressure-derived distance to water surface and range less than 85% of that distance. The 15% cut is a conservative surface sensitivity. A wet row is one with at least one usable measurement. Take the longest contiguous run of bins with at least 90% availability among wet rows. Require at least five bins and at least 80% complete rows in each fortnight. The descriptive test chooses this interval over all 28 days. Every forecast and stress comparison fixes it using the **first fortnight only**. The moving comparison uses the lowest and highest two valid bins of one unbroken wet column. It chooses the reference crossing from those two band means, so reference-event counts may change.

## Reversal and uncertainty checks

[The common detector](observed.py) requires a negative-to-positive or positive-to-negative crossing with stable direction over at least two samples on each side. Confirm the sign reaches 0.02 m/s within the local support on each side, with a separate 0.05 m/s sensitivity. Interpolate only within adjacent observed timestamps. Opposed samples require both simultaneous magnitudes to meet that threshold with different signs. The near-slack count uses ±30 minutes around each eligible column turn. Report single samples and event occupancy separately.

A match requires exactly one same-direction crossing per series within ±90 minutes of the observed sampled-column event. Reject ambiguous matches and intervening gaps. The two individual crossings may therefore be separated by more than 90 minutes. Timing error is the mean of the absolute lower and upper event errors. Compare those errors using joint matches only, alongside observed events and missing matches for each arm independently. A missing match is not itself proof no turn occurred. It can also mean the prediction was too early, too late, ambiguous or separated by a gap. The lunar report also counts matched individual turns independent of the column event and separately applies a 90-minute penalty per missed observed pair.

The primary bands are the two lowest and two highest retained bins, with equal nominal bin thickness. For the depth halves, split an odd middle bin equally. Their mean reproduces the sampled column mean, equivalent to a volume-weighted mean at unit horizontal area over the measured thickness only. No extrapolation to the unobserved bed, surface or width. The upper and lower quantities are velocities along the channel. They are not vertical velocities and they cannot establish salt flux without paired concentrations.

Call the ordering consistent only for at least twelve matches, at least two thirds of events in the median direction, absolute median greater than one original sample and consistent median sign with ≥80% coverage and ≥12 events at both heading rotations, both subsampling offsets and both column halves. Report how many individual leads exceed twice the nominal sampling interval, allowing a full interval of timing uncertainty per depth. Also test neighboring bins. Event percentiles describe the actual spread of turns and are not instrument error bars. A constant clock error cancels in a same-instrument difference but can still bias comparisons to other instruments.

A synthetic common harmonic with a controlled 20-minute lead recovers the lead and drops an event crossing a deliberately missing interval. The 28-day harmonic phase calculation fits an intercept, a trend and six sine/cosine pairs for M2, S2, N2, K1, O1 and M4. The M2 phase difference is wrapped to a half-period on either side of zero. Close frequencies are unresolved, and a harmonic phase is distinct from individual reversals affected by residual currents.

## Conditional response with a measured mean

In [response.py](response.py), with depth mean U and half-difference D, output U + D below and U − D above. The historical challenge approximates a 20-minute lead by multiplying the observed backward time derivative by tan(ω·10 min)/ω at the M2 frequency. The two-term fit uses speed and its backward derivative over the previous twelve minutes. A third term permits a steady exchange. The memory variant also uses a saturated signed trailing mean and the derivative multiplied by a saturated trailing speed. Trailing weights decay with a 30-minute time constant, truncated after an hour. Only Roe's first fortnight estimates the shared coefficients. A common first hour after launch or a gap is removed from all methods.

[stress.py](stress.py) uses the sampled thickness H and drives D with

`dD/dt = G − λD − Cd |U + D| (U + D) / H`.

G is zero or a fitted constant. The drag coefficient grid is 0.001, 0.0025 and 0.005. Constant damping times span 600–9,600 seconds. Speed-dependent damping scales with hypot(U, 0.05)/H. Fit the integrated finite differences in the first fortnight by a bounded search with trapezoid quadrature. The new shear follows from an implicit scalar equation for y = U + D. The signed root of A y + B y |y| = R is `2R / (A + sqrt(A² + 4B|R|))`. The diagnostics retain balance and any positive work from drag and damping. This checks dissipation for those terms only. A residual forcing can do work. Each gap resets shear to zero. Exclude the first hour of history after startup or reset. Compare with the shared Roe coefficients, a locally estimated regression, a local harmonic half-difference and the common mean. All candidates use the concurrent measured U, so their errors measure reconstruction of shear and cannot be quoted as forecast accuracy.

## Fortnight-ahead tests

[windows.py](windows.py) splits periods at 14 elapsed days. Seven NOAA/USGS site labels yield twelve supported historical development windows when May 2022 is included. Missing periods remain recorded. [outlook.py](outlook.py) fits the first fortnight only, predicts days 15–28 and reports daily and pooled errors at the same valid timestamps. Five frequencies are M2, S2, K1, O1 and M4, with intercept. The predicted harmonic derivative is analytic. The two simple references hold the last measured velocity of each half or repeat the latest available prelaunch two-M2-period segment. Recurrence uses the nearest timestamp and its own matched mask. A missing nearest reading stays missing.

[lunar.py](lunar.py) adds N2 and Q1 for the primary candidate. The alternatives add only N2, include MN4 and MS4, or regularize the four added frequencies with a fixed penalty of 0.05 times the count of valid training samples on each added sine and cosine coefficient. Another variant estimates shear from the last hour of predicted mean current, acceleration and a fading, bounded speed response trained in the preceding fortnight. It uses only prelaunch velocities to initialize history. The analytical harmonic mean remains unchanged. The target-velocity masking check recomputes predictions with all second-fortnight measurements hidden and requires equality. It is not an operational observation-delivery check.

The original independent-layer result is the comparator. Recheck all earlier RMS values to within 10⁻¹² m/s before running the reserved records in the same frozen program. The final two new months at CM24 and CM31 were opened once for this calculation. There was no refit to the target period and no post-selection of the primary candidate. Less error and at least twelve common events in each direction, better timing on common pairs, no additional dropped turns and adequate coverage were all required on every supported fresh window. [The compact checks](checks.txt) weight RMS by the count of valid observations and timing by common matched events.

## Full numerical replay

Keep public observations in a separate private scratch area. Use a clean checkout with LF newlines. Run [the acquisition script](acquire.py) once in a new empty acquisition directory, or use the earlier verified raw files and their proof records. It uses the NOAA and ScienceBase public services only and requests one 310 MB ZIP. No archive members are extracted. ScienceBase MD5 is checked on receipt. Do not retry on rate limitation. This study used no direct NWIS query.

A full replay uses the same byte identities listed in [support.json](support.json). The [staging helper](replay.py) checks current URLs, byte counts and SHA-256 before linking exact inputs to a distinct scratch path, preserving both retrieval records. If any product changed, stop. Do not replace a digest to bypass a mismatch. The public numerical audit needs no survey files.

```sh
# STUDY is the absolute path of this directory. WORK is an empty scratch root.
set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
cd "$STUDY"
export ST="$WORK/acquired/bed-observed"
mkdir -p "$ST/raw"
python acquire.py agency
python acquire.py archive
INPUT="$ST/raw"
export ST="$WORK/replay/bed-observed"
mkdir -p "$ST/out"
python replay.py "$INPUT"
cp ./*.py ./*.sha256 ./*-plan.md ./reader-correction.md "$ST/out/"
cd "$ST/out"
python intake.py
cmp support.json "$STUDY/support.json"
python slack.py
python response.py
python independent.py
python outlook.py
python stress.py
python lunar.py
python quickcheck.py
```

All runs used assertions and no network after acquisition. The original inventory command failed on the scope of a Python loop index. The [reader correction](reader-correction.md) preserves it alongside the corrected reader and the original failed method hash. Use intake.py for replay. The seven study records, source hashes, controls and adverse outcomes are intentionally retained. The public checks and an independent fresh-scratch staging and coverage replay were verified on the designated research guest. On a different numerical platform, tiny floating-point differences may stop hash-dependent follow-ups. In that case keep the frozen calculations intact and compare the public evidence separately.

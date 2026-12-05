# Independent Sacramento pulse and seasonal-control comparison

This experiment tests the earlier local Verona–Freeport routing result on dates
outside the April/November river-development cohort. It compares fixed routing,
constant-offset and storage alternatives using observed upstream boundaries.
It is a conditional physical hindcast, not an as-issued forecast or a contaminant
travel-time validation. No candidate is selected for production here.

[Completed results](RESULTS.md) retain every control and target comparison;
[results_summary.json](results_summary.json) contains all 288 unrounded scores,
18 storage ledgers, geometry/source receipts and independent arithmetic checks.
The two winter pulses show useful local error reductions but mixed timing, with
most of the apparent improvement attributable to the constant-offset choice.
They do not justify universal routing replacement or 14-day forecast claims.
The subsequent [independent upper-river search](UPPER_SELECTION.md) retained all
228 candidate origins but found no complete, nonoverlapping eligible pulse.
It produced no new upper-river score and does not validate upper travel times.

## Selection before prediction

[selection_plan.json](selection_plan.json) declares every daily origin considered
in three May–October 2026 strata, before candidate scores. The selector uses only
the upstream Verona hydrograph and finite-support counts at Verona, American and
Freeport. It never selects on Freeport amplitudes or model errors. Every candidate,
including rejected windows and no-support outcomes, is retained in the immutable
selection artifact. All three selected post-April windows are non-pulse controls:
May 15, July 25 and September 15, each lasting 14 days.

Because those controls lacked closed excitation, a separate
[winter plan](winter_plan.json) was frozen before any candidate scores were read.
It retains the same prominence, coverage and timing rules. Its selected windows
begin January 4 and February 21, 2026, both with closed upstream pulses and 100%
primary observation support. January's Verona daily-mean pulse rises about
481 m³/s above its 72-hour baseline, peaks on day 2 and reaches half-excess
recession on day 9. February's excess is about 554 m³/s, with peak on day 8 and
half-excess recession on day 12. March 1 is retained as a non-pulse control: its
maximum is at the starting boundary. **March overlaps the February window and
must not be counted as another independent event.**

The selection requires a peak on days 1–10, excess of at least the larger of
20 m³/s and 10% of the pre-origin baseline, and a subsequent half-excess crossing
before day 14. Separated equal maxima and boundary peaks are not closed pulses.
Completely continuous primary support takes precedence; the declared secondary
support class is at least 98%. Below that is a no-support result. These rules were
not relaxed after the calendar controls or winter selection.

Through Wilkins–Verona/Freeport predictions use no post-origin target discharge
as an input. However, the dates were selected for the local experiment using
Verona's upstream waveform: secondary through-Verona timing is therefore
selected on its target hydrograph, not an independently selected upper-reach
timing test. An upstream Wilkins selection would be needed for that claim.

## Fixed attribution controls

Every target/window compares the following on exactly the same finite samples:

| Alternative | Mainstem routing | Pre-origin constant offset |
| --- | --- | --- |
| Persistence | Target's previous 72-hour mean | Not applicable |
| Old zero transit | Existing wave rule, no tributary gauge-to-mouth lag | Included |
| Old central transit, anchored | Existing wave rule plus central tributary lags | Included |
| Old central transit, absolute | Same existing route and tributary lags | None |
| New translation, anchored | Historical area-derivative travel scales as delays | Included |
| New translation, absolute | Same new delay rule | None |
| New storage, anchored | Coupled linear storage, same new time scales | Included |
| New storage, absolute | Same coupled storage | None |

The offset is fixed from the target's pre-origin mean minus summed upstream
pre-origin means. It is a diagnostic bias control, not a measured missing water
source. Only the absolute storage chain has the reported conservative hydraulic
accounting. Comparing new translation with new storage isolates the declared
storage/attenuation hypothesis; comparing old and new routes also changes the
section and flood-wave laws. None of these comparisons identifies omitted drains,
diversions or backwater terms.

The post-April controls reuse the frozen pre-April geometry. Winter calculations
refit **both** legacy hinged mainstem shapes and new area power laws using only
positive complete measurements before January 1, 2026. Recent Bear/American fits
use that cutoff too. The historical 1987–1998 Gridley proxy remains an upstream
proxy for the lower Feather; no modern lower-reach survey is invented. The
November 2026 line geography postdates these events. This geometry revision is
declared, and the modern method is being applied retrospectively.

The unchanged coupled solver integrates all reservoirs and their interface flux
integrals simultaneously. The same integrated volume leaves and enters adjacent
stages. The declared five-times-total-time-constant warmup restarts after missing
forcing. Fourteen days of history are supplied, but actual common prediction
coverage is still reported rather than presumed from raw-data coverage.

## Wave timing and score support

Native 15-minute discharge scores retain MAE, RMSE, bias, NSE, signed covered
volume and positive-excess volume. Retrospective hourly Godin scores apply the
same 24/24/25-hour filter to observations and predictions. Missing native knots
invalidate affected hourly/filter support; the filter never fills a gap. Peak
and half-excess recession timings are null if support is gapped, prominence is
too small, or the event touches a window boundary. No cross-correlation search
or observed best lag is inserted into the predictions.

The centered filter uses 35 hours of later support, so its timestamps are
diagnostics, not operational forecast availability. A 14-day window is 336 hours;
the interval between its first and last retained knots is at most 335.75 hours
at 15-minute spacing and 335 hours at hourly spacing. Report the window and the
covered intervals separately.

Observed Verona/Freeport crest separation is labeled **apparent flood-wave lag**.
American River contributions, lateral exchanges and tides can change which crest
is observed. It is not a tagged-water transit measurement. USGS distinguishes
wave speed from water/solute travel, and recommends tidal filtering for tidal
discharge analysis. See the [USGS tidal-filter documentation](https://water.usgs.gov/usgs/osw/adaps/tidal_filter.html)
and [USGS flood-wave versus water-particle discussion](https://pubs.usgs.gov/fs/FS-168-97/).

## Reproducible source and execution boundary

Public observations come from the [USGS continuous-data API](https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous)
and CDEC FSB event discharge. Raw pages, pagination, download times, approval
status, qualifiers and hashes are retained. Downloads now may contain revised
historical observations; no as-issued data-availability claim is made. The frozen
April input closure is verified before historical geometry is read. All 36
pre-origin source means passed the declared 80% coverage gate in the six selected
windows, so the existing shared parameter-availability gate does not suppress a
valid local result in this cohort. It should be separated before general use
where upper-only stations are unavailable.

```sh
python tools/validation/river_independent/fetch.py OBS --plan PLAN
python tools/validation/river_independent/select_plan.py OBS SELECTION --plan PLAN
# Preserve/hash SELECTION before scoring:
python tools/validation/river_independent/run.py APRIL_FROZEN_DATA OBS SELECTION NEW_OUTPUT --plan PLAN
```

The two plans, every selection candidate, pre-score declaration, complete
trajectories, numerical budgets and all scores must remain together. Existing
outputs are not overwritten. Use the compute server's tested Python environment
and native runtime; no production service or UI change is part of this work.

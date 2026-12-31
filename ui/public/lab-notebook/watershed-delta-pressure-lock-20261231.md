# Does an issued pressure forecast help on genuinely future tides?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/watershed-delta-pressure-lock-20261231.html) · Prospective Martinez forcing · 2026-12-31 · running

Two independent weather runs were sealed at 07:08:04 UTC, after the nominal 06:00 analysis. First eligible observations are 07:15 for water and 07:30 for pressure. Both traces passed the fallback checks. Accuracy remains unscored.

## Question

Does the pressure improvement survive with a real issue clock, and can a candidate decline unsupported weather without changing its original forecast?

## Method

Attempt a new Martinez issue at a nominal December 31 06:00 UTC analysis cutoff. Use the earlier fixed station pair, dual-format CDEC level, NOAA tide and prior measured pressure, and a single ECMWF IFS initialization on December 30 at 12 UTC. If either observation is missing exactly at 06:00, use the most recent full UTC hour at which both sources are already supported, no earlier than 03:00. Never choose by measured skill. The actual receipt and seal times determine the earliest eligible target. No data after the nominal cutoff enter the fit.

Keep the seven-day tide registration and original first-day blend. Compare the direct pressure candidate to that control, then a secondary six-hour response. Keep a GFS sensitivity only if independently available. Require at least 80% pressure and level lookback hours, a supported cutoff, a valid datum, a complete 14-day horizon, a single acceptable initialization aged 12 to 24 hours at cutoff, hourly modeled pressure at the right location, and source digests and timestamps known by the private release time. Use the same timing and units as the earlier weather study. Decline absent, stale, non-finite, unphysical or conflicting inputs. Test exact unchanged fallback and no mutation independently.

Lock each supported trace and every source hash before any outcome access. The earliest scored point must be strictly later than the seal. The partial first day discloses its lead coverage. Score verified matching 15-minute levels, pressure at 30-minute matches and paired tidal phases. Report first day, week one, week two and full span only on their own support. Require 80% occupied hours of the planned span, at least 24 matched readings and elapsed window completion. Do not claim a full 14-day prospective test from a shorter post-seal segment.

Check downstream behavior in the independent November study and a broader chronological set where causal pressure and original tides are available. Preserve the unmodified gates, initial states, inputs and timings. Include comparison to the archive forced by measured stage only as a diagnostic. Independently assess where hydraulic differences matter outside the six southern gauges. Retain the live solver and public forecasts unchanged.

## Measured

Seal and receipt times, eligible future forecast hours, original and pressure predictions, transparent fallback reasons and independent measurements by lead.

## Results

The six input responses arrived from 07:06:50 through 07:06:54 UTC. All 685 CDEC level records agreed across both encodings. The latest observed level and pressure fell exactly at the 06:00 cutoff. Both weather runs began eighteen hours before that cutoff and covered all 337 hourly endpoints.

Actual sealing at 07:08:04 left 334 hours, 51 minutes and 56 seconds of future time. First eligible targets are 07:15 for water and 07:30 for pressure. No outcome was accessed when sealing.

The optional helper matched both experimental traces to within 0.000000000001 m. All 23 negative tests per weather source returned the unchanged control. Constant pressure, pressure sign and reference-shift tests passed. Attempts to score day one, week one and the full nominal interval early stopped before requesting data.

## Physics

Air pressure raises or lowers coastal waters. The seven-day tide registration already includes some background water level, so the pressure correction replaces only the anomaly from that earlier mean. A six-hour response is a secondary hypothesis for finite estuary storage.

## Prediction

Advance pressure should help the first forecast week. Future errors can vary strongly by weather system. The original control must remain exactly unchanged if pressure inputs fail validation.

## Decision

Retain the operational control while this future comparison matures. Use the actual seal for eligibility. No forecast promotion or provider substitution.

## Limitations

A late receipt cannot count as known at the nominal analysis time. A single issue can be misleading. Inverse-barometer assumptions do not resolve wind setup, tide distortion or runoff.

## Reproduction

Retain sealed inputs, full traces and source digest checks privately. Publish scientific receipts and aggregate evidence only.

## Record history

- 2026-12-31 · Registered the new future-only cutoff and fail-closed requirements before attempting the particular forecast retrieval.
- 2026-12-31 · Completed both immutable forecast traces, verified the original data and tested fail-closed handling. The earliest first-day check is January 1 at 06:00 UTC.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/watershed-delta-pressure-lock-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/watershed-delta-pressure-lock-20261231.json)

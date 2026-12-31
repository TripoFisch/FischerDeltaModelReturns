# Do long tidal forecasts survive the production path?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tidal-window-integration-20261231.html) · Forecast verification · 2026-12-31 · completed

The extended runs preserved the tested fields through the station readers. Browser and release verification are still open.

## Question

Do the extended water fields reach the existing transfer protocol, archive and viewer while retaining a real short-horizon fallback?

## Method

Validate the candidate on the same private December 31 inputs as tidal-endpoint-guard. The first-stage solver has 15 days of requested water beyond each marine source time. Let the earliest supplied boundary reduce that span where no continuation is supported. No artificial tail in the Bosporus. Use the preceding signed clock and level rules for the Netherlands and Venice. Preserve the existing interpretation of held flow and of missing measured inputs. Ask NOAA for sufficient future astronomical support through its normal fetch path. Confirm every native and decoded prefix against the earlier trial and all extended endpoints, with no missing fields or shifted days.

Keep forecast values only through 14 days from actual publication in the station evidence archive. Preserve the existing short-lead reports, and verify long-lead readings appear only after measurement. Check publication clocks, the notice of synthetic tide assumptions, reviewer-facing score coverage and browser day-file handling. Bound the wire format using the actual solver step interval, the maximum spin-up and the validated new horizon. Require isolated tests of input rejection, timeouts and the fallback path before activating anything.

## Measured

Release and study water fields, timing, packet size, branch support, field archive capture and browser clocks.

## Results

In an isolated worker round trip, all 4,367,008 decoded numerical values agreed exactly with the previously registered long runs. Fields included channel-end flows, water level, depth, area and salinity where modeled.

Seven domains reached 15 days from the marine origin, allowing for issue lag. The Bosporus stopped at the supported four-day boundary. For the three longer dedicated station archives all 1,344 quarter-hour samples per gauge survived an off-grid publication. Each other general ledger reader reached its actual last field.

The largest response was 28,782,323 bytes. Rhine–Meuse took 46.27 seconds locally through the worker protocol, below its 90-second limit. These times exclude network latency.

Six detached worker tests passed, including timeout fallback, invalid clock and corrupt field rejection. The first isolated harness missed the transport dependency in a child process and was corrected before rerunning all six.

The regional browser checks covered the eight tidal displays in Chrome and Edge with private fixtures. At the short boundary, one hour beyond the final supported interval was unavailable. A release or track after that boundary was refused. The supported day-file and placeholder checks passed.

The linked section study added forecasts for 38 instruments across the four remaining regional models. The read-only replay of the December 31 midnight score retained every previously scored value and added only future coverage. The older regional summary retains its 48-hour limit. The separate full scorecard covers issued leads through 14 days where available.

## Physics

Every decoded numerical value was unchanged on the matched clocks. Late river boundaries are held where needed and forecast tide extensions cannot anticipate new storm surges.

## Prediction

The new limits retain available future samples and stop at actual field cutoffs. The new hours still require subsequent observations.

## Decision

Keep the longer transmission and display limits with the existing boundary-specific exceptions. Monitor the first real issues for support and receipt timing.

## Limitations

A transfer rehearsal is not a live publication. The new future days require later measured outcomes.

The browser tests used offline main-river fixtures and actual regional tidal files. The 14-day support check is about available lead times. It cannot establish long-range accuracy.

## Reproduction

Run python tools/validation/tidal_window_integration_20261231/checks.py for the saved endpoint, field and archive audit.

For a new measurement, use the tidal-endpoint-guard inputs and compare every decoded day file against its extended control. Test the station archive with publication 3,667 seconds after the boundary origin. The private worker uses the same serialization with network communication replaced by a local invocation.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · The private production candidate loaded the 15-day clocks for seven regions and the four-day source forecast for the Bosporus. The first harness selected the old installation and a later partial test copy lacked two prior validation fixtures. Verified the package path and restored the original network_salt_units and network_weather fixtures. All 161 targeted regression tests passed. Whole-run worker, archive and browser checks remain.
- 2026-12-31 · All eight worker round trips and the isolated guard tests passed. Browser verification remains open.
- 2026-12-31 · Completed the browser clock, score archive and all-region worker checks. The extended coverage remains staged for the planned release.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tidal-window-integration-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tidal-window-integration-20261231.json)

# Do independent state archive intervals clarify the role of flood memory?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-statehistory-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

A broader archive overturns the apparent gain from delaying the original bank response.

## Question

Can delays and drainage be tested across all three Woodland winters using the California event archive, separately from the limited federal window?

## Method

Stop all further USGS retrieval after the federal service returned a rate limit after nine dates. Preserve that partial study separately. Request only YBY sensor 1 event readings for the three prior days attached to all twenty registered images, using the state archive path already checked. Use only times before the image and keep the common USGS optical level at the image clock. Compare Pacific standard time against seasonal Pacific time. Require 30 minute maximum gaps, independently for both. No interpolation through missing days.

Apply the same fixed two-day linear, fast-fill, slow-fill and peak memory tests and a one-day linear alternative. Compare with the instantaneous level over matched eligible days, repeat over all paired federal windows and record mixed results. Keep optical verification and time history distinct. The pressure scale is measured in metres, with no explicit pump, temperature or flow assumptions.

As an alternative use the change in stage across the preceding three days to identify rising and falling water. Compare nearby station levels across dates. Report direction and matched coverage without inventing a hysteresis correction.

## Measured

Require lower error for all supported winters, both optical interpretations in strictly forward 2023, and no adverse high-flow shift before considering a delayed response for transfer. Preserve the source-specific exclusions and disagreements.

## Results

The state event archive supported 18 dates and 117,593 clear samples. A gap over 30 minutes excluded 5 January 2017 and 27 January 2019. Seven dates also had complete federal history.

Using standard time, one-day smoothing increased errors from 19,397 to 22,762. Holding the highest level for 72 hours increased them to 26,138.

With a separate offset learned outside each target year, holding the peak lowered 19,394 errors to 13,696. The spectral test in 2023 improved from 17,201 to 12,172. The 2017 result tied at 943, and on the seasonal clock 2019 also tied. No method qualified across winters.

## Physics

Part of the gain depends on a compensating stage offset. The physical surface still overpredicts water after a peak.

## Prediction

The 2023 cases use other winters to estimate offsets. Both arms know the observed station level at verification.

## Decision

Do not install a fixed time response. Test the direction of draining and rising water at matched stage.

## Limitations

The two portals probably share the same gauge. Timing and completeness may differ. A matched history is a check on reproducibility, not evidence of two independent gauges.

Similar agency histories may originate in the same sensor. The fitted offset and memory can trade off against each other.

## Reproduction

Use the Woodland archive and earlier Woodland inputs described in the field guide. Keep raw observations outside the source tree. Pin the input versions and use the listed Python environment.

From the repository root run python -B tools/validation/hope216_margin_20261230/verify216.py STUDY_CACHE EARLIER_ROOT with network access disabled. The verifier replays the unchanged controls and checks all study results.

## Record history

- 2026-12-30 · Registered 2026-12-30T16:00:50.689639+00:00 before examining new evidence.
- 2026-12-30 · Completed 2026-12-30T16:21:14.933261+00:00. The common offline replay verified the source and results against preserved inputs. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-statehistory-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-statehistory-20261230.json)

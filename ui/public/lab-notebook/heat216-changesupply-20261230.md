# Can the new weather-driven thermometer improvement withstand a missing donor?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-changesupply-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

The new weather input preserved its average advantage after removing each supplying channel separately.

## Question

What happens if one of the six external water inputs disappears, with fresh or delayed readings across the rest?

## Method

The new air estimate reached all seven launch windows, but multiple thermometers still contribute to the slow regional transfer. Losing one source can change the median or force a local fallback.

## Measured

Recheck the seven historical 2026 launches through 334 hours at the first six and 332 on 19 November. The original six gauges supplied 50,345 readings and 46,089 exact 24-hour pairs. The added ten supplied 18,031 readings and 16,612 pairs. Five further gauges with 12,884 readings are reported separately.

## Results

Registered before comparing these estimates.

Each of the 94 gauge and launch combinations was checked with fresh inputs and a four-hour delay, with all sources present and six possible single omissions. This gave 1,316 matched cases. Twelve delayed cases used the existing fallback for insufficient donors. No fresh case needed it.

Against the preceding paired forecast with the same outage, the smallest average improvement among fresh cases was 0.0168°C at six and 0.0213°C at ten. With delayed input the corresponding minima were 0.0141 and 0.0207°C. Week-two levels also improved in each group.

For temperature changes, the smallest fresh advantage was 0.0027°C at six and 0.0045°C at ten versus the paired forecast. The mean advantage also survived each omission on the five complete gauges.

## Physics

An outage removes the same external thermal increments from every alternative, leaving the local thermometer, weather trajectory and physical reach untouched. A fallback retains only the local modeled temperature change.

## Prediction

No single donor accounts for the gain. This test cannot establish independence from the seven dates or protect against simultaneous correlated outages.

## Decision

Keep the candidate for independent historical or future validation. Single-source robustness does not remove the outstanding uncertainty about launch dates.

## Limitations

No established timely water receipts, instrumental uncertainty guarantees or timing-matched competitor forecast. Keep every protected period closed.

The complete subset of additional thermometers has only five gauges. Their repeated observations within a forecast are correlated. Treat the difference of two gauge readings as another uncertain measurement. Tiny numerical differences can be much smaller than sensor uncertainty.

## Reproduction

Run python -IB tools/validation/heat216_change_20261230/audit_changesupply.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T18:53:08.267971+00:00.
- 2026-12-30 · Keep the candidate for independent historical or future validation. Single-source robustness does not remove the outstanding uncertainty about launch dates. Recorded at 2026-12-30T18:56:50.277665+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-changesupply-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-changesupply-20261230.json)

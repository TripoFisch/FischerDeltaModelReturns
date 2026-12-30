# Which location on each modeled channel matches the station?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-chainage-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

At Rio Vista, the conductance and sediment locations are much closer to the archived map coordinate than the registered temperature location. Neither placement is confirmed.

## Question

At the six temperature sites, are the locations used for conductivity, temperature and sediment consistent with the mapped instruments and with each other?

## Method

A station identifier can survive relocation or be assigned different distances by different studies. In a long tidal reach those interpretations can differ even when the modeled channel is correct.

## Measured

Compare distances along the designated channel, map gaps and alternative arc-length conventions. Use the earlier Turner coordinate and two CDEC anchor coordinates already in the repository.

## Results

Registered before comparing these estimates.

The Rio Vista channel positions differ by 4,122 hydraulic feet, or 1,256 m. On the mapped line their separation is 1,374 m when scaled by the model length. The CDEC point projects to 8,907 hydraulic feet. Its distance from the configured EC and sediment position is 382 m and from the thermometer position 1,323 m.

Interpreting distances as unscaled meters along the line gives 545 m and 954 m gaps, still favoring the EC position. The CDEC point itself lies 342 m off the mapped centerline. Turner Cut shows a 121 m scaled separation between EC and temperature, shrinking to 92 m under the other convention.

At Mallard Island the registered positions coincide and the listed point lies 350 m from the line. The sensor coordinates available for this audit provide no independent anchor for Beldon Landing, Holland Cut or Old River at Highway 4. Their nominal EC and temperature distances differ by 0, 163 and 45 feet respectively.

## Physics

Survey length and model length differ. A bank-mounted instrument, historical relocation or different channel references could produce a mismatch. Even the nearest line need not pass through the gauge.

## Prediction

This check compares mapped positions only. The earlier temperature benchmark used a volume mean and cannot change through relabeling.

## Decision

Keep the station register unchanged. Compare all reported placements on the same simulated channel field, then seek independent historical metadata before resolving the discrepancy.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

Station depth and placement at each historical issue are not verified. A station code alone does not resolve a physical location.

## Reproduction

Run python -IB tools/validation/heat216_optics_20261230/audit_chainage.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T15:56:29.171730+00:00.
- 2026-12-30 · Keep the station register unchanged. Compare all reported placements on the same simulated channel field, then seek independent historical metadata before resolving the discrepancy. Recorded at 2026-12-30T15:59:56.787605+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-chainage-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-chainage-20261230.json)

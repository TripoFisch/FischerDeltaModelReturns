# River source support and conditional state uncertainty

The [strict upper-event screen](../river_independent/UPPER_SELECTION.md) remains
unchanged. This separate study asks which gaps are present in the provider
records and whether explicit uncertain forcing can preserve storage memory
without pretending that missing values were observed.

## Raw-source audit

[source_gap_audit.json](source_gap_audit.json) retains every classified missing
run, source-page identity and hash. The audit verifies the downloaded USGS
pagination chain and source identity, checks the existing fixed-PST CDEC clock
against the native grid, and separates absent rows, sentinels and rejected
quality flags. It does not impute a value or infer an instrument outage.

Warm FSB has 68 explicit −9999 knots and 36 absent knots in nine runs; winter
has 56 sentinel and 44 absent knots in 12 runs. The June 23 FSB sentinel run
contains 48 native knots, or 12 hours. Warm Verona has 820 ESTIMATED knots in
two long runs plus 122 absent knots; winter Verona is complete. No off-grid
timestamp, inconsistent boundary duplicate or missing retained pagination page
was found. The initial classifications therefore point to provider support and
quality, not an obvious acquisition omission. A fresh query could still reveal
subsequent revisions; these receipts describe the retained bytes.

An alternate product must be checked for actual measurement and location.
[USGS Nicolaus 11425000](https://waterdata.usgs.gov/monitoring-location/USGS-11425000/)
lists historical daily discharge rather than a modern continuous replacement.
Station 11425001 is named routed flow. Neither was substituted as an independent
modern measured lower-Feather boundary. FSB and retired FBL are colocated; adding
them would double-count a source. No unverified boundary was injected.

```sh
python tools/validation/river_support/audit_sources.py OBSERVATIONS_ROOT NEW_AUDIT.json
```

## Frozen conditional-state experiment

[plan.json](plan.json) was frozen before candidate scoring at
2026-12-05T00:47:15Z, December 4 in the user's local time. Its SHA256 is
`f7bf7e18c3b386b1445c27d7a7910a1352dc7bbb2f2eb526df3d191543986d4b`.

The artificial control uses the previously evaluated July 25 window. It requires
complete aligned forcing over history, score and padding, then hides fixed
1-, 6-, 12- and 24-hour Feather-inlet blocks. The reference is the identical
unmasked **model trajectory**, not observed river truth. The real-data diagnostic
uses June 17, the earliest previously screened June pulse origin with complete
Wilkins and greater than 99.9% Verona support. No candidate score selected it.

Lower, held-point and upper input histories are propagated through the unchanged
exact coupled cascade. The two upper-cap scenarios are fixed at 2 or 4 times
each source's pre-origin 72-hour native maximum, with a 1 m³/s floor; during a
gap, the cap also includes the last known inlet value. Missing lower input is
zero and the point hypothesis holds the last input. Known inputs are never
capped. There is one shared initial complete state and the original initial
warmup; a later gap widens state uncertainty rather than reinitializing it.

These bounds are explicit scenarios, **not guaranteed physical limits, calibrated
probabilities or total forecast intervals**. The study records actual omitted
source values outside assumed bounds, model-truth containment, uncertainty width,
availability and numerical budgets. Unknown initial state, geometry, omitted
laterals and measurement errors are not included. The real comparison retains
all eight prior controls, native and identical retrospective Godin scores on
common support, and separately labeled own-support metrics. Actual target gaps
remain missing; no crest is invented.

```sh
python -m pytest -q python/tests/test_river_support.py
python tools/validation/river_support/run.py APRIL_FROZEN_DATA INDEPENDENT_OBSERVATIONS NEW_OUTPUT
```

The source parser, original cascade, strict screen and all earlier results are
unchanged. No production deployment or new routing/storage coefficient is part
of this experiment. The [completed results](RESULTS.md) and
[compact audited receipt](results_summary.json) retain every control and both
cap scenarios. State continuity recovers support, while matched accuracy is
essentially unchanged; forcing-only bands are not calibrated forecasts.

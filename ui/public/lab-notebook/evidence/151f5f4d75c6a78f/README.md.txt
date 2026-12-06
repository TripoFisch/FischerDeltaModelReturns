# Elevation checks across three regions

The first shared passive check now runs on actual retained observations. It
improves provenance and rejects unsupported comparisons; **no forecast gain or
hydraulic correction is claimed**. The event and stations were fixed before the
new source acquisition and gradient outcomes in [plan.json](plan.json).

The November 21–28 UTC panel contains 6,720 verified, unflagged NOAA levels at
four Columbia stations and 6,048 RWS levels at six Meuse stations. RWS marks the
readings unchecked (`Ongecontroleerd`); they enter only the secondary view.
One Grave reading has an unknown quality code and remains excluded. The retained
Sacramento store supplies 672 gauge-height readings at each of three gauges, but
its current gauge-zero metadata does not establish a historical common-datum
tie. No absolute Sacramento gradient was admitted.

| Endpoints, upstream to downstream | Mapped along-water distance | Eligible nominal gradient samples | Reverse-gradient samples |
|---|---:|---:|---:|
| St Helens to TEMCO Kalama | 17.917 km | 1,680 good-only | 529 |
| TEMCO Kalama to Skamokawa | 69.681 km | 1,680 good-only | 531 |
| Skamokawa to Astoria | Unavailable | 0 | Not scored |
| Eijsden to Maastricht | Unavailable | 0 | Not scored |
| Steyl to Well | 29.191 km | 1,008 secondary | 0 |
| Grave below to Lith above | 23.534 km | 1,007 secondary | 49 |

The numbers are diagnostics of the sourced water levels, not proof of reversed
discharge or a measured friction slope. Exact timestamps are paired without
interpolation or gap filling. Native sampling/averaging, national datum
realizations, total uncertainty, covariance and distance uncertainty remain
unresolved. The module reports these limitations and never converts missing
covariance to independence. Water-level differences remain reported even where
the mapped distance is refused.

Two geometry problems are explicit. Eijsden projects onto the beginning of the
published Meuse line, about 499 m away; clipping it there would shorten the
station-to-station path. Astoria is more than 5 km from the published mapped
centreline, so the current geometry cannot support that nominal gradient
operator. No path was moved to make either comparison pass. Other station
offsets and the exact selected path are retained in [results.json](results.json);
these are published representative centrelines, not newly surveyed sections.

## The concrete ingestion repair

The old SWOT adapter discarded the distinction between good and suspect
passes, along with product identity and uncertainty. New ingestion explicitly
selects RiverSP D, retains QC and its bits, WSE/width/signed-slope uncertainties,
reach/pass/granule/SWORD metadata, native UTC time and a content-addressed CSV.
It rejects unsupported or missing units, nonfinite values and explicit
reach/product mismatches. Conflicting same-time passes require explicit revision
selection. A later bad/fill revision now replaces the formerly accepted value
with a gap, instead of leaving stale good data active.

The actual three-reach source panel contains five rows: two bad rows near
Keswick and three suspect passes farther downstream. Thus there are **zero
good-only SWOT passes** in this small fixed panel. The two lower-reach suspect
slopes are negative and are retained with that quality. They are not assimilated
or treated as precise river gradients. Current replies identify SWORD 17c;
configured reach centres came from 17b. The discrepancy is preserved, not hidden
behind a generic product label.

The existing viewer width check remains a 60-day median comparison to a model
element at representative flow. It now publishes good/suspect/unknown counts
and an explicit support label; old unqualified values remain unknown. The
passive experiment does not call that output pass-time validation.

## Reproduce and inspect

`source-evidence.tar.gz` contains all 13 provider replies and their request/hash
manifest. `snapshot.json` is a compact read-only transaction from the operational
store plus published geometry/context; current stored versions are not an
as-issued archive. `run.py` verifies source and plan hashes, uses
`fdmr_geo.elevation`, and writes the full paired rows with exclusions.

```sh
PYTHONPATH=python python tools/validation/elevation_checks/run.py --output /tmp/elevation-results.json
python -m pytest python/tests/test_elevation.py python/tests/test_swot.py
```

Compute root: `/srv/fdmr-compute/research/elevation-checks-20261206w`.
Runs use the shared capped research slice, 1 CPU, 3 GiB, zero swap and one numerical
thread. The first calculation attempt used system Python without NumPy and
failed; the existing `/home/fdmr/venv/bin/python` succeeded. The initial capture
misspelled the USGS `gage_height` parameter and omitted those series; it was
retained privately and corrected before the final report, with the same frozen
sites/window. No missing-data conclusion relies on that initial mistake.

Independent review found and reproduced stale good values after bad SWOT
revisions and nonfinite UTC support in the first implementation. Both were fixed
and regression-tested before integration. The source/parser tests also cover
quoted CSV, unknown QC, missing values, covariance, local dated datum ties,
lake-at-rest and reverse gradients. See the [shared implementation guidance](../../../docs/quality/passive-elevation-checks.md).

Next: verified historical datum ties and spatial operators, measured connected
storage, and native pass-time model levels. Changing velocity or flood extent
before those checks pass would turn a data-quality repair into unsupported
calibration.

Final integration review also repaired unknown-QC revisions and invalid datum-tie
validity bounds. All 64 targeted native elevation, SWOT and publisher tests pass
on compute; the existing passive results reproduce unchanged. The
[final receipt](final-native-verification.json) records exact source hashes.

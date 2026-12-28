# Upper-river data gaps: missing records and rejected quality, not an obvious download fault

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/20261204-river-source-gap-audit.html) · River budgets and transport · 2026-12-04 · completed

The retained source records contain real support gaps: explicit missing values, absent timestamps and estimated-data flags. Pagination, station identities, duplicate consistency and native timestamp alignment passed the audit. We found no verified modern substitute for the missing lower-Feather measurements.

## Question

Did the strict upper-river timing screen fail because our acquisition lost data, or because the retained provider records do not support a continuous measured comparison?

## Method

Keep the completed strict upper-event screen and its exclusions unchanged. This is a source audit, not a relaxation of the validation gate.

Verify immutable USGS and CDEC raw hashes, complete retained USGS pagination, station and sensor identities, units, timestamp grids and duplicate consistency.

Classify each unsupported native timestamp separately as an absent provider record, an explicit missing-value sentinel or a rejected quality flag. Inspect every contiguous run.

Check alternate source identities before treating a routed or retired gauge as independent modern measured forcing. No alternate flux was injected.

## Measured

Missing and flagged native knots and runs for warm-season and winter Wilkins, lower Feather and Verona.

Pagination closure, source identity, timestamp alignment and duplicate agreement.

## Results

Warm lower-Feather FSB has 68 explicit −9999 knots and 36 absent knots in nine runs. Winter has 56 sentinel knots and 44 absent knots in 12 runs.

The June 23 FSB sentinel run contains 48 quarter-hour knots: a 12-hour gap. A June 9 absent-record run lasts six hours.

Warm Verona has 820 ESTIMATED knots in two long runs and 122 absent knots. Winter Verona has all 10,272 expected finite knots.

Warm Wilkins has five absent knots and winter has one. No off-grid timestamps or conflicting duplicates were found; all retained pagination chains close.

USGS Nicolaus 11425000 supplies historical daily discharge rather than a modern continuous replacement; 11425001 is named routed flow. FSB and retired FBL are colocated. None supplies a verified independent modern replacement in this study.

The failed strict upper-timing eligibility gate therefore remains valid. The separate conditional-state experiment records what happens when missing inputs are represented explicitly rather than invented as observations.

## Physics

Unsupported forcing does not justify erasing river storage or claiming an exact replacement inflow. It requires explicit assumptions and continued water accounting; the companion state experiment tests that treatment.

## Prediction

This audit demonstrates source support and quality limitations, not improved forecast accuracy or validated upper-river travel time.

## Decision

Retain the strict exclusions. Preserve the raw gap classifications and treat uncertain forcing explicitly in a separate declared experiment; do not substitute a routed or retired series as independent truth.

## Limitations

An absent API record does not establish a physical sensor outage, and providers may later revise historical records.

Agreement with the existing fixed-PST native grid is not an independent validation of absolute clock semantics.

Estimated target values were not silently promoted to measured truth. No exhaustive search of every historical alternative was claimed.

## Reproduction

Run tools/validation/river_support/audit_sources.py against the immutable independent and independent-winter observation roots.

The source_gap_audit.json receipt records the checked page hashes, source identities and every classified run. Its SHA256 is ec7be7b33e2dc9e2b4f60041ed437019bbb04190c0e01a63d1b767797f0df199.

## Record history

- 2026-12-04 · Running-study notebook opened after initial raw-source inspection. Initial counts are diagnostic observations; no candidate score, frozen experiment outcome or success claim has been added.
- 2026-12-04 · Raw audit is now reproducible and retained; conditional-state plan frozen at2026-12-05T00:47:15Z (December4 local) before any candidate scores. Study remains running.
- 2026-12-04 · Completed raw-record audit and separated its final source findings from the companion missing-forcing state experiment. This final write-up follows the audit; it is not a new preregistration.
- 2026-12-05 · Reviewed explicit physics, prediction and decision badges during the publication audit. Removed automatic keyword inference, which could mistake negated gains or retention of a control for candidate success. Original measurements, result prose and evidence are unchanged.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/20261204-river-source-gap-audit.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/20261204-river-source-gap-audit.json)

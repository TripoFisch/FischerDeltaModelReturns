# Does the New York striped bass calendar match real boat trips?

27 December UTC on `2c413af12eb527d4f11546e4c291d5fca22b6455`. The
[boat inventory](boats.md) showed 142 positives in 583 interviews in
2014–19 and 438 in 1,017 in 2021–25. Overall rates, total hours
and trip counts inside and outside the four peak months were seen.
No scores or monthly outcomes have been compared. Regard this as
a retrospective test of seasonality, never a published forecast.

## One observed outcome per individual trip

Use only the accepted Hudson and Raritan private or rental boat
sample, first target striped bass. A positive means one or more
observed kept, reported kept or released striped bass on that trip.
Use a binary outcome, not a count of fish. The comparison is conditional
on fishing. The forecast has no knowledge of hours to be fished, party
size, location, regulations or target-day weather. Omit 2020 entirely.

Use 2014–19 for fitting and 2021–25 for evaluation. Keep the
[configured month weights](../../../regions/ny-harbor/fishing.toml)
as written. Separate the seasonal component from closures, other
environmental factors and the feeding advice. To compare a weight
with a binary outcome, set the mean predicted trip probability on
training trips equal to the training encounter rate. Apply a constant
multiplier to the seasonal weights for that purpose. Cap at 1, adjusting
the multiplier only on training trips if necessary.

* Compare a flat earlier rate, the rescaled model season and a new
  month-specific rate. For the new rate give each month the weight of
  40 additional trips at the overall training rate. Do not use later
  months, daily water or lead-dependent parameters. Report months with
  no training support. Keep the flat control separate from holding
  a last reading. The public archive does not verify contemporaneous
  availability of the previous interview. Do not report a persistence
  score or an external model win.
* Report Brier score (mean squared probability error, lower is better),
  predicted and observed positive trips, the 10th to 90th percentile
  of signed monthly rate errors, and year-by-year errors. Give all trips
  equal weight. Report days represented, hours per trip, the
  April–May and October–November peaks separately, and all other
  months as a third group. Include a check weighting calendar
  months with samples equally, and describe whether the sign holds
  after omitting each evaluation year. Report unsupported months and
  differences in sample composition. Do not interpret repeated trips
  within a day as independent evidence.
* A useful season must beat the flat score by 5% overall, beat it
  in at least three of five years and under each deletion, lower
  equal-month error, avoid more than 5% deterioration against flat
  in each group and have overall mean predicted probability within
  five percentage points of observed. For the alternative to advance,
  require all the same conditions against the model season too. Also
  require each group to cover at least 20 trips on ten dates in each
  period. Report failures without retuning. Even a pass justifies
  another test only. The question here concerns the month, so the
  same number applies one or fourteen days ahead. No daily lead
  skill follows from this. No change to model, closures or advice.

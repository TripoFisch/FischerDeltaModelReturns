# Does the daily timing correction still help after solar exposure changes?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-combined-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The combined estimate reduced temperature error from 0.5466 to 0.5418°C and one-day change error from 0.2553 to 0.2512°C. The gains survived each station omission. Holding still won three of the seven starts.

## Question

Will the small solar exposure and daily smoothing gains hold together across sites, dates and changes?

## Method

Combine the equivalent-depth sunlight adjustment with a fixed one-day spread in the slow part of the forecast. Compare an alternative exposure calculation based on time per unit depth and another using a wider channel travel time spread.

Recalculate the score after leaving out each thermometer in turn. Require improvements in both temperature and 24-hour changes against the earlier individual components. Keep the earlier event and date requirements.

## Measured

Evaluate 50,345 matched point temperatures and 46,089 differences over 24 hours. Average station errors within each start and give all seven starts equal weight. Test 39 strongest daily events independently.

## Results

The primary combination scored 0.5418°C versus 0.5466°C for the earlier projection, 0.5444°C for the solar adjustment, 0.5439°C for one-day smoothing and 0.8469°C for holding. The two alternatives gave 0.5425 and 0.5421°C. The primary result for available week two was 0.641°C versus 0.648°C for the earlier projection.

The primary combination improved five of seven starts and five of six station means against the fixed projection. Its average advantage was 0.0031°C or more after omitting any single date and 0.0027°C or more after omitting any single thermometer. Rio Vista worsened by 0.27% overall.

Error in 24-hour changes fell from 0.2553 to 0.2512°C. The strongest daily change had the right sign 26 times and occurred within one day 14 times out of 39. On the September 18 Rio Vista start the strongest cooling still came on day four, but the forecast understated its magnitude by 0.200°C versus 0.172°C before the combined adjustment.

The primary estimate beat holding four times. Holding was closer in August and both September runs. Widening the spread beat holding five times and lowered error in week two to 0.622°C, but it failed the event check and lost the average gain over the prior projection when one start was omitted.

## Physics

The two adjustments affect different parts of the estimate. Their combined gain does not establish the correct physical travel path, exchange mechanism or channel mixing width.

## Prediction

The primary combination cleared the event criteria and improved both component scores. The absolute temperature comparison still missed required date wins and the strongest day was usually more than one day off.

## Decision

Keep these estimates as research comparisons. Do not change the public forecast. Test thermal changes at upstream boundaries and actual travel timing before relying on the event dates.

## Limitations

The combination was selected after seeing its components on these dates. There is no independent seasonal test and measurement uncertainty may be larger than the average improvement. The date and station exclusions test the score, not a recalibration with missing gauges.

Measurements were retrieved after issue. This only changes estimates at monitored locations, without altering the simulated heat delivered to downstream water.

## Reproduction

Run check_public.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered the two-factor comparison, site exclusions and limitations before joining the estimates.
- 2026-12-30 · Preserved all three combinations, component comparisons and station exclusions. No operational change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-combined-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-combined-20261230.json)

# How easily could the apparent 23 wins against DSM2 disappear?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-river-margin-20261231.html) · Forecast verification · 2026-12-31 · completed

The experimental rule beat DSM2 at all 23 conductivity stations on the historical comparison. Eighteen gains survived the stress tests over 14 days. Sixteen survived on day 14 alone. The two extra gains at Mossdale and Freeport are sensitive to which days we observe.

## Question

Which gains for the two-river candidate survive common measurement uncertainty, date omissions and changes in model release?

## Method

Use the unchanged forecast file from delta-river-turnover-20261231 and the same December 31 00 UTC verification archive. Require all 350 original station and lead-day comparisons. Keep the full conductivity denominator, including published Sturgeon wherever the experimental estimate was unavailable. Compare against DSM2 and issued Sturgeon separately. Include holding only on the common subset with a usable pre-issue reading. Keep days 1 and 14, all fourteen days, the later three-day starts and the latest one-day starts separate.

For each gauge measure the change in mean squared error, giving equal weight first to forecast pairs and then to distinct recorded times. Test the lowest remaining advantage after leaving out each single observation and its repetitions, each UTC publication date, each observation date, and each three-calendar-day observation block in turn. Report when omission leaves no data. Also require a majority of individual publication dates to favor the candidate. No row is deleted from the original score.

Calculate the signed constant correction in conductivity that would produce an exact tie. Also find the smallest worst-case absolute and proportional bounds on a common reading error that can overturn a result. All forecasts using the same timestamp see exactly the same perturbed observation. Sum their signed differences before taking absolute values. Stress arbitrary reading changes bounded by 1, 2 and 5 percent of the measured value. These examples are hypothetical, without assigning a tolerance to any instrument. Check that the analytic change agrees with explicit perturbations.

Call a station win stable for this study only when it wins on both weighting schemes, on a majority of launch dates, after each omission with sufficient data, and against arbitrary two percent common reading changes. Report incomplete omissions separately and do not award stability when an entire sample can disappear. Examine the closest margins and check whether the majority survives for both reference forecasts and holding. The historical windows were already used for development. This cannot validate the new method on fresh data.

Additionally omit every originating model release in turn, keep the worst remaining gain and count releases with a positive mean square advantage. Test equal weight for each release. Require every release omission to leave observations and retain a gain, together with positive release-balanced improvement, for a release-resistant station. Apply those requirements in addition to the original stability definition. Measure the effect of the final two-river step separately against its own envelope reference on the same two sites. Treat unchanged rows as ties. Report gains and losses by model release where coverage permits. None of the new prospective starts enter this experiment.

## Measured

Conductivity error in µS/cm, distinct recorded times, publication dates, largest influence of omitted blocks and hypothetical measurement error needed for a tie.

## Results

The full historical panel contained 51,890 pairs using 12,009 distinct readings. The median RMS error across gauges was 33.79 versus 82.41 µS/cm for DSM2. All 23 gains survived removal of each single release. Eighteen survived all tests. Seventeen survived against issued Sturgeon and sixteen against holding on the supported records.

On day 14 the 1,855 pairs used 1,350 distinct readings. Equal weight per reading or per release left 22 of 23 wins against DSM2. Omitting a release in turn left 21. Sixteen survived all checks against DSM2, fifteen against issued Sturgeon and thirteen against holding.

Excluding observations on December 25–27 reversed the day 14 result for Mossdale. Excluding the December 16 forecasts reversed it at Freeport. A hypothetical adverse change of about 0.90 percent in readings could also erase the day 14 advantage at Freeport. The sensitivity at Mossdale was 2.55 percent.

Against the preceding envelope estimate on day 14, the final step helped on five of fourteen launch dates at Mossdale and two at Freeport. Neither gain qualified as stable. Newer one-day starts won at 15 of 23 against DSM2 and were too short for the three-day omission test.

All 350 original comparisons reproduced. Three synthetic tests passed. The audit retains 355 station comparisons and 1,627 release comparisons including the shorter windows.

## Physics

The result depends partly on river events affecting many overlapping starts. A sensitivity bound indicates how observations could change the ranking. It cannot diagnose a broken instrument or establish a causal response to river flow.

## Prediction

Most of the advantage comes from the earlier salt corrections. The final step alone has yet to demonstrate an improvement that transfers beyond particular dates.

## Decision

Do not promote the correction or advertise an all-station win. Use the already locked prospective test and require further independent river conditions.

## Limitations

Overlapping forecasts and the same storm do not supply independent trials. No sensor uncertainty, meteorology or model input is inferred from these stresses.

Only a new prospective run can test whether the correction transfers. Any analysis of a particular date is exploratory.

## Reproduction

Run river_margin.py on the original historical archive and verified turnover forecasts. See README.md for the definitions and evidence tables.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Do not promote the correction or advertise an all-station win. Use the already locked prospective test and require further independent river conditions.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-river-margin-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-river-margin-20261231.json)

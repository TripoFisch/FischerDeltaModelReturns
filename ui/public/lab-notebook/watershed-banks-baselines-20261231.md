# Is the modeled shape better than holding the inlet or pump value?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/watershed-banks-baselines-20261231.html) · Canal transport · 2026-12-31 · completed

Holding the last Banks observation scored 38.00 µS/cm, versus 65.12 from the inlet-adjusted prediction. The adjusted model beat that control on day one, then lost across the remaining lead ranges.

## Question

Across the six earlier starts, how much does the modeled time variation add beyond holding either measurement steady?

## Method

Use the original six historical starts, same unaltered HBP target records and the already evaluated direct time offset. Do not examine any forecasts or readings in the locked December window. Treat this follow-up as exploratory. Retrieve only HBP measurements in the 25 exact hourly periods before each historical issue. Use the already archived CLC history. Apply the same flags, timing rules and coordinates as previously. Means require at least 18 accepted hours.

Compare only on identical hours to the direct corrected model. Keep complete controls, both Banks segments, all starts, both seasons, and the earlier eligibility checks. Include lead intervals of hours 1 through 24, 25 through 120, 121 through 168 and 169 through 336. For each arm show the corresponding paired number and error in µS/cm.

Apply the previous minimum four starts, summer and fall, 80% coverage, majority of daily and start wins, overall RMS and absolute bias, and seasonal RMS tests separately for each control and location. Document any failure. Holding a reading is a baseline, not an independent forecast competitor. Retain the prospective design unchanged.

## Measured

Measurement availability before issue, exact common pairs at each lead, RMS, mean bias, absolute median and day wins at both segment choices.

## Results

Registered after observing the historical model and CLC results, before collecting prior-hour HBP records. No changes to the new private prospective test.

Across 1,948 pairs at the primary location the adjusted model scored 65.12 µS/cm against 38.00 for the last Banks observation, 40.63 for the Banks average and 48.11 for the inlet average. The adjusted model beat each constant in one of six starts. The second location failed too.

On day one the adjusted estimate gave 16.42 µS/cm against 22.80 when holding the last reading, but the previous Banks mean gave 14.30. During the second week the model missed by 80.35 against 42.18 for the last reading. The historical sensor inputs were retrieved after the modeled period.

## Physics

The tidal signal and changing salt supply can appear upstream before the pumping plant. A tide-scale inlet mean may itself explain much of the future signal. If the travel and tidal dynamics improve forecasts they should reduce the remaining error against a frozen observation.

## Prediction

Compare the direct pre-issue CLC offset from the prior experiment with the unadjusted channel model, the held inlet mean, the latest valid Banks reading no older than 12 hours and a 25-hour Banks mean. Require gains against all naive controls before claiming the dynamic model provides incremental value.

## Decision

Reject a rollout based on this initial gain. Examine how to retain the observed water already in storage and how the entering water changes over the forecast.

## Limitations

Retrospective station data can contain revisions. The historical experiments have already informed the choice of arm and cannot establish future skill.

## Reproduction

Use the original held HBP and CLC station files in the private seasonal directories. Do not overwrite them.

Follow tools/validation/canal_banks_gate_20261231/README.md for exact source receipts, commands and limits.

## Record history

- 2026-12-31 · Registered a separate skill audit against independent pre-issue HBP values after the apparent conductance improvement from CLC.
- 2026-12-31 · Recorded the complete seasonal comparison and split the early and later errors. No change to the locked December issue.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/watershed-banks-baselines-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/watershed-banks-baselines-20261231.json)

# Can changes in heat entering at Freeport improve downstream forecasts?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-headwater-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

The new river forecast improved on the existing constant temperature at Freeport but lost to simply holding the last measurement. Taking the forecast downstream also made the Delta estimate slightly worse.

## Question

Will one-day upstream heat forecasts travel far enough to improve temperatures and rapid changes in the Delta?

## Method

For each start use the earlier seven days at Freeport to estimate average daily temperature change and average surface heating. Estimate the upstream depth from water volume divided by surface area. Each forecast day separately adds one day of change to the constant inflow temperature, adjusted for the difference between forecast and earlier heating. Fall back to the existing constant if fewer than five days have adequate coverage or the latest reading is more than four hours old.

Run the full solver with only the named Sacramento source altered. Compare the resulting change to the response from shifting and adding one-day pulses. Apply the change to the previous combined station estimate with its 25-hour handoff. Test the slope and weather separately by the same approximation.

## Measured

Freeport errors are weighted by entering water volume over 6,547 measured positive-flow intervals. The seven starts contribute equally. Across six downstream sites the same 50,345 matched pairs support errors at each station and start. Evaluate changes exactly 24 hours apart separately from levels.

Require five wins against both upstream alternatives. Require downstream gains after dropping any start, on at least four sites and in both regions. Guard against harm above five percent by site, forecast period and at Rio Vista on September 18. Apply the earlier event and level checks to corrected station forecasts.

## Results

At Freeport the new estimate missed by 0.919°C on average, compared with 0.946°C for the constant and 0.862°C for holding the last measurement. It beat those alternatives on three and two starts, respectively. Trend alone missed by 0.883°C and weather alone by 0.992°C. October 3 and 18 lacked five usable earlier days and retained the constant.

The full downstream solver error rose from 0.8156 to 0.8177°C, winning two dates and no sites overall. September 18 Rio Vista worsened by 8.3 percent. Holding the last reading across the station tests gave 0.8469°C.

Adding the routed change to the combined station estimate took its error from 0.5418 to 0.5430°C. The 24-hour change error barely improved from 0.25123 to 0.25113°C. The slope-only approximation reached 0.5411°C on levels but missed the safeguards.

On five active dates at Rio Vista the shifted-pulse approximation differed from the full route by 0.008 to 0.028°C root mean square. Agreement on the two unchanged starts is automatic.

## Physics

Daily local heating and a recent trend do not adequately describe the heat carried into the model by the Sacramento River.

## Prediction

The forecast failed the incoming-water comparisons and the independent downstream safeguards. Marginally better changes in a day do not resolve the level errors.

## Decision

Keep the existing inflow treatment. Check whether actual changes in the incoming river could explain the timing of errors downstream before investing in a more detailed upstream forecast.

## Limitations

None of 3,246 earlier Freeport measurements had a verified retrieval by issue. All precede or coincide with the issue by observation time. The weather forecast was archived. These comparisons are retrospective development tests.

The local depth and surface forcing approximate the upstream heat history. They cannot represent the timing of water releases from farther upstream. Differences this small cannot establish a field improvement.

## Reproduction

Run review_scores.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered source predictions, exact transport and convolution checks before running them.
- 2026-12-30 · Completed seven full replays. No tested source forecast passed the comparison requirements.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-headwater-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-headwater-20261230.json)

# Methods and evidence

## Physical setting and data

DWR describes the [hatchery supply and return in the low-flow reach](https://water.ca.gov/-/media/DWR-Website/Web-Pages/News/Public-Notices/Files/FeatherRiver_Final_IS-MND_November-2022.pdf#page=35) and the [junction with Afterbay releases](https://water.ca.gov/-/media/DWR-Website/Web-Pages/News/Public-Notices/Files/Final-Pulse-SEIR_ADA-Compliant.pdf#page=110). The published 600 cfs operating reference is a comparison, never a substitute for the measured flow. The [station catalog](identity.json) records the search box and sensor metadata. See also the earlier [gauge and map checks](../bay_spawn_exposure_20261229/shoreline.md).

|Site and CDEC sensor|Use in this study|
|---|---|
|TFB 20 and 46|Fish barrier flow and volume|
|ORF 20 and 25|Hatchery flow and temperature proxy|
|TAB 272 and 15|Afterbay outflow volume and storage|
|THA 85|Reported total release from the prior archive|
|WQ4 and WQ5 25 and 61|Alternative upstream temperatures and paired oxygen coverage|
|FRA, FTA, FOW and GRL 25|Riffle, below junction and two downstream temperatures|
|GRL 20|Gridley flow|

The ORF volume caption mentions 24 hours. That convention is unsafe to apply at other sites. The hourly TFB flow volume divided by 3,600 seconds reproduced the concurrent flow within 0.045% relative absolute disagreement in each summer. Dividing by 86,400 gave about 95.83%. The hourly interpretation at TAB closes the reported total much more closely. TMT storage is not a measure of just the Afterbay. No TAB outlet thermometer was identified. An upstream thermometer need not represent intake temperature. The WQ4 and WQ5 sites are identified by their codes, without assigning them to an unconfirmed intake.

[2023](support-2023.json), [2024](support-2024.json) and [2026](support-2026.json) supports retain raw URL receipts, hashes, counts, duplicate checks and quality status. Event data use exact hours only. The oxygen audit counts nonmissing paired stamps separately and never passes oxygen numbers into a forecast. CDEC JSON dates must equal observation stamps. Convert fixed standard time to UTC by adding eight hours, independent of summer query bounds. Test a summer civil-time interpretation separately. Daily records end at 08 UTC. Water timestamps alone do not establish when data were published or revised.

## Measurements and forecasts

The [flow check](of_balance.py) compares branches and tested offsets on simultaneous records. Relative disagreement divides the sum of absolute differences by summed reference flow. Offsets use paired support and include the zero-delay control on the same hours. Daily comparisons require 18 paired hours. See [2023](balance-2023.json), [2024](balance-2024.json) and [2026](balance-2026.json) tables. [June 2024](periods-2024.json) and [June 2026](periods-2026.json) retain the daily conditions on known failures and their preceding weeks. Averages are over available days for that variable. Storage divided by release is an indicative time, with other exchanges and withdrawals unknown.

Let s be the initial daily share released by the Afterbay. Infer return temperature by subtracting the low-branch contribution, (1−s) times FRA temperature, from the mixed FTA value and dividing by s. A worst-case ±0.3°C error in both thermometer readings can move that estimate by 0.3(2−s)/s degrees even with exact flows and perfect mixing. The candidate uses it only for s of at least 0.2. Mixing, tributaries, travel time, cross-section differences and measurement location are additional uncertainties.

The [forecast module](of_models.py) uses daily water temperatures and regional NOAA GEFS control air forecasts. The atmospheric proxy averages three readings per forecast day from the earlier [archived forcing](../bay_thermal_source_20261229/forcing_source.py). All checked products precede the reconstructed launch. No future change in operations is supplied. For the stirred reservoir, net heating per day is throughput divided by effective storage times inlet minus store temperature, plus an atmospheric rate times equilibrium minus store temperature. Each term uses its own temperature difference. The exact linear step holds coefficients fixed over one day. The estimated atmospheric rate assumes the measured initial heat balance is stationary, falls back to 0.2 per day when unsupported and is bounded to 0.05–0.5. The departure method instead assumes the unknown non-atmospheric heat flux exactly balances the initial state. Both are scenarios. Pumping, storage changes, winds, direct solar and actual vertical exchange are unresolved.

Return prediction is mixed with the prior forecast at FRA. The transport tests carry the full change, half the change, or a delayed and attenuated change to FOW and GRL. The latter gives the previous day a weight of 0.25 and 0.5 respectively and multiplies the result by the exponential of the negative weight. These are sensitivity tests without verified travel times. The selected held method needs valid proxy coverage but does not evolve temperature with that value. Its proxy sensitivity table therefore tests support only.

## Reading the evidence

For each year consult the candidate table, score summary and later-measurement diagnostics.

|Season|Alternatives|Forecasts and perturbations|Hindsight and date-specific leads|
|---|---|---|---|
|2023|[trials](trials-2023.json)|[scores](scores-2023.json)|[diagnostics](diagnostics-2023.json)|
|2024|[trials](trials-2024.json)|[scores](scores-2024.json)|[diagnostics](diagnostics-2024.json)|
|2026|[trials](trials-2026.json)|[scores](scores-2026.json)|[diagnostics](diagnostics-2026.json)|

In the score summary, branch is the earlier hybrid, hold the last reading, mean the previous daily average, and half the selected route. Day 14 errors use the final 24-hour period. Daily and hourly measures use days with 18 valid hours and retain available hours. Clean daily temperature requires all 24 hours without flags. Separate starts are May 26, June 9 and July 1. Joint conditions use the same forecast and observed discharge screens for all temperature trials, including temperature persistence. They require Gridley flow above 109.004 m³/s, the earlier summers' estimated upper quartile. Temperature cutoffs describe conditions in the water and are not biological or regulatory ratings. The gate reports missing positive support separately.

The 39 daily starts per year cover May 26–June 16 and July 1–17. When 14-day windows overlap they share observations. For each start the [forecast input test](of_inputs.py) removes later readings, rebuilds all inputs and compares them exactly. Reconstructed main paths must reproduce the archived forecast. The temperature perturbations move launch histories only. Civil time shifts both history and scoring stamps, with the last hour omitted from history. Embargo removes just the latest hour. The tests do not reconstruct actual CDEC data latency. [Synthetic checks](synthetic.json) cover branch conservation, no return, equilibrium and the exact thermal step.

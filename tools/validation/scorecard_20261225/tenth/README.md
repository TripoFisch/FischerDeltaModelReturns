# Estuary salt and Sandy’s storm tide · 25 December 2026

Rotterdam and Benicia passed their independent historical checks. Both still underestimate important salt peaks. Moving the ocean boundary farther offshore improved Keansburg’s crest but left the higher storm tide on the wrong side of Raritan Bay. Live forecasts are unchanged.

## Decisions

| Scorecard row | What changed | Decision |
| --- | --- | --- |
| Amber · Rotterdam | Deep chloride peak error fell 7.1% across 217 tides. The model undershot all 21 new peaks. | Promote the historical replay. |
| Amber · Benicia | Deep conductivity error fell 3.4% across 17 periods and 8.5% over the last five flood days. | Promote the historical replay. |
| Amber · Hurricane Sandy | The wider grid put South Amboy 22 cm above Keansburg. Observations put it 12 cm below. | Keep the existing storm model. |

The [protocol](protocol.md) set the checks before development. We reproduced all 30 [previous salt replays](../ninth/README.md) and used their dates for development. We froze each selection before collecting two new periods per region. Results below compare the previous and selected methods at the same times and depths. RMSE means root mean square error and MAE means mean absolute error. Pooled RMSE weights each valid observation equally.

A promotion selects a historical replay for future comparisons. The scorecard stays at 18 green, 8 amber and 0 red. The checks cover two additional periods per estuary after a large development search. They do not establish live forecast skill.

## Rotterdam · How much salt enters at depth

The previous replay held the deepest Hoek van Holland reading constant below 9 m. The [selected method](nl_selection.md) extends a positive chloride gradient only where it steepens between the two deepest sensors. It continues the excess slope below 9 m, tapers it to zero over 4.5 m and caps the concentration at the highest deep reading so far. It integrates chloride over the actual cross section. The upper measurements, water levels and gauge clocks are unchanged.

| Deep chloride at Lekhaven | Previous | Promoted |
| --- | --- | --- |
| Development · 196 peaks MAE | 1,132 mg/L | 1,048 mg/L |
| September 2014 validation · 13 peaks MAE | 1,477 mg/L | 1,456 mg/L |
| May 2025 validation · 8 peaks MAE | 2,535 mg/L | 2,318 mg/L |
| All 217 peaks MAE | 1,205 mg/L | 1,119 mg/L |
| Peak timing MAE | 119 min | 113 min |
| Average modeled peak | 1,213 mg/L | 1,303 mg/L |
| Upper, middle, lower RMSE | 606, 690, 814 mg/L | 568, 655, 749 mg/L |
| Lower minus upper RMSE | 510 mg/L | 506 mg/L |

Extending the deep profile alone improved peak MAE but worsened the vertical difference. The selected trial uses the channel’s Manning roughness and water depth to estimate friction velocity in the mixing term, and a calibrated longitudinal mixing length of 440 m, up from 330 m. Two of eight full trials passed development. We also screened 28 variants over shorter sets. No Lekhaven observations enter the boundary.

The trial beat 68 of 68 original scores and 49 of 68 previous scores. The [Rijkswaterstaat records](https://waterinfo.rws.nl/) show a mean peak of 2,395 mg/L. The new model undershot 192 of 217 peaks, up from 191. In September 2014 it averaged just 189 mg/L against 1,645 measured. May timing error increased from 66 to 75 minutes, while September improved from 138 to 101. The [coverage record](coverage.md) explains the move back from September 2023. The new rule added an average of 683 mg/L to the deep incoming profile in September 2014 and 600 mg/L in May 2025. The much smaller September gain at Lekhaven warrants a check of where the model loses salt between the mouth and the harbour. The 2014 test is much older than the other cases. The separate Lake 658 benchmark remains open.

## Benicia · Salt during the retreat of a flood

The [selected method](bay_selection.md) distinguishes a short freshwater pulse from sustained flow. It averages net inflow over 25 hours and measures the range of those averages over the most recent 500 quarter-hour samples. The range limits how strongly freshwater can suppress extra vertical mixing in nine San Pablo Bay cells. The 1,200 m³/s transition is calibrated. Only the mixing rule changes. The river discharge, initial salt inventory, ocean profile and four-day warm-up stay fixed.

| Conductivity at the Benicia bridge | Previous | Promoted |
| --- | --- | --- |
| Development · 15 periods at depth | 8,788 µS/cm | 8,537 µS/cm |
| January 2023 validation · deep RMSE | 9,057 µS/cm | 8,030 µS/cm |
| June 2025 validation · deep RMSE | 7,808 µS/cm | 7,537 µS/cm |
| February 2024 · last five days at depth | 2,198 µS/cm | 2,011 µS/cm |
| Ebb · 171 readings | 2,425 µS/cm | 2,121 µS/cm |
| Flood tide · 309 readings | 2,062 µS/cm | 1,948 µS/cm |
| Final day · modeled deep mean | 524 µS/cm | 670 µS/cm |
| All 17 periods · deep RMSE | 8,749 µS/cm | 8,452 µS/cm |
| Upper and vertical difference RMSE | 5,923 and 4,907 µS/cm | 5,754 and 4,795 µS/cm |
| Mean absolute period bias at depth | 6,147 µS/cm | 5,683 µS/cm |

The [USGS bridge gauge](https://waterdata.usgs.gov/monitoring-location/USGS-11455780/) averaged 2,156 µS/cm at depth on the final day. At 15:00 UTC on 14 February the gauge reached 10,500 µS/cm. At that same time the model improved from 667 to 1,100. The new daily maximum was 1,137 at 14:15. That was closer in time but lower than the previous daily maximum of 1,547 at 23:45. April 2023 deep RMSE rose from 9,210 to 10,009 µS/cm and May 2023 rose by 207 µS/cm. January’s upper sensor error also rose by 105 µS/cm. June’s vertical difference error rose by less than 1 µS/cm.

Three of eight full trials passed development. We screened 116 further variants on subsets. Changing only the initial salt front or the direction of stirring made other periods worse. The promoted method beat all 54 original comparisons and 40 of 54 previous ones. The five-day subset counts once in the pooled scores. Ebb and flood samples use the same reference bottom velocity throughout. Port Chicago water levels are a separate test.

## Raritan Bay · How the storm tide crossed the bay

The [USGS crest table](https://pubs.usgs.gov/of/2013/1043/pdf/ofr2013-1043.pdf#page=24) places Keansburg at 4.206 m at 00:54 UTC on 30 October 2012 and South Amboy at 4.087 m at 00:42. These are total storm tides relative to NAVD 88. The difference below compares separate maxima.

| Sandy experiment | Keansburg | South Amboy | South Amboy minus Keansburg |
| --- | --- | --- | --- |
| Measured | 4.206 m | 4.087 m | −11.9 cm |
| Previous grid · 233 m | 3.822 m | 4.040 m | +21.8 cm |
| Wider grid · 233 m | 3.875 m | 4.091 m | +21.6 cm |
| Wider grid with radiation · 233 m | 3.690 m | 3.891 m | +20.1 cm |
| Wider grid with Sandy Hook correction · 372 m | 3.842 m | 4.086 m | +24.5 cm |
| Wider grid with Sandy Hook correction · 233 m | 3.858 m | 4.091 m | +23.3 cm |

We moved the eastern edge about 5 km seaward using the same GMRT terrain. The wider grid retained the river and Battery inputs, bank storage, measured winds, atmospheric pressure gradient, rotation and momentum transport. We compared specified water level with two conditions that allow outgoing long waves to leave. The radiation tests assume zero external normal velocity, which limits how much incoming momentum they represent. All variants still depend on a reconstructed ocean crest after the Sandy Hook gauge failed at 23:36 UTC.

On the 233 m grid the wider fixed boundary put Keansburg at the right time but 33 cm too low. South Amboy was 24 minutes late. On the 372 m grid, using the difference between simulated and prescribed Sandy Hook levels to correct only the offshore input reduced the Hook error from 14.8 to 5.2 cm. South Amboy passed individually, but Keansburg remained 36 cm low. On the finer grid South Amboy again passed individually and Keansburg remained 35 cm low. Relative volume imbalance stayed below 3 × 10⁻¹⁴ across all 17 runs. Neither validation station was used to infer the offshore level.

We checked independent [temporary USGS stations](https://pubs.usgs.gov/of/2013/1043/downloads/Table3_Sandy.xlsx) against the nearest active water cell within 1.5 km. We excluded wave-height instruments. On the finer fixed grid, errors at three Staten Island sensors ranged from 23 to 97 cm low. One Brooklyn sensor was 49 cm low and another was 9 cm high. A Middlesex County sensor was 50 cm high and 118 minutes late. The matched cells were 106 to 1,258 m from these gauges. Local exposure and shoreline placement need checking before those differences can be assigned to wave physics.

The radiation case peaked 36 minutes late in December 2022 and 42 minutes late in January 2024. With the corrected fixed level, December was 18 minutes early. January was six minutes late but 12 cm high with worse paired RMSE. Neither passed. The [published USGS plot](https://pubs.usgs.gov/sir/2016/5085/sir20165085.pdf#page=43) supplies context only. We left all 220 missing Keansburg readings blank. No storm trial met the promotion criteria.

## Reproduction

- Run `python recheck.py` here to reproduce the [decisions](evidence/decisions.json) from the archived results with the standard library and assertions enabled.
- For simulations, use the previous review’s environment, extract the archives in [inputs.json](inputs.json), and set FDMR_EVIDENCE_ROOT to the absolute checks-data directory and FDMR_RESULTS to a fresh absolute output directory. The USGS station table is pinned by SHA-256. Station collection is separate from the archived runs.
- Run `python run_tenth.py` for the full manifest. FDMR_JOBS controls concurrency. Run `python run_tenth.py test` for the physics checks and offline decisions.
- Run `python run_tenth.py preferred rotterdam may25nl` or `python run_tenth.py preferred benicia jun25bay` to use the new historical methods.

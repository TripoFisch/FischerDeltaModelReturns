# Forecast experiments for the Sacramento and San Joaquin rivers

A station forecast answers what a particular sensor might read. A hydraulic run computes how much water and salt moved. A reconstruction with historical forcing can test the second question even when it cannot tell us what anyone could have forecast in real time. The three comparisons below keep those distinctions visible.

## How much can we predict from the river itself?

At thirteen USGS sites we reconstructed the forecast from readings at or before the cutoff. One station on one date is one test. First compute the root mean square error at the available quarter hours. Then give each eligible test one vote. Every comparison within a row uses the same readings. Site counts can change by horizon. The [support table](mouth-coverage.csv) includes exclusions. Errors measure signed discharge in m³/s. The sign follows each gauge.

| Set | Complete starts | Hold last | Simple tide | Longer tide at quarter strength | Add the nonlinear correction | Last day with and without that correction |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 18 familiar dates during 2022–24 and 2026 | 206 of 234 | 805.03 | 220.35 | 203.53 | 188.35 | 223.13 to 209.23 on 201 starts |
| June and December of 2016 and 2020 | 41 of 52 | 975.74 | 260.72 | 237.65 | 213.32 | 227.45 to 198.72 on 41 starts |

The simple tide repeats the fitted frequencies over the coming fortnight around the last 25-hour mean. The next column adds a quarter of the change suggested by a longer record and nine frequencies. The last ingredient estimates repeatable changes of wave shape after removing the constant and the already fitted frequencies. It contributes a quarter of the estimated extra signal. No measured future river flow is supplied to this forecast.

The new dates matter. On the 41 held-apart tests the last ingredient reduced 38 errors, missed 129 rather than 146 observed reversals and gave 57 false reversals instead of 67. [The event counts](mouth-rollup-events.csv) include a separate quiet band. We match turns of the same direction within 90 minutes without crossing a data gap. Turn counts are pooled. Timing errors apply only to matched turns. These are statistical instrument estimates. A change to the computed current would require separate checks of stage, flow continuity, transport and downstream effects.

## Does a good salt result hold up away from the input gauge?

On 233 Bay station starts the local adjustment to a salt replay reduced mean conductivity error from 433.93 to 424.57 µS/cm. Only 100 of 231 eligible comparisons beat keeping the last reading. Conductivity is an indicator of salt. It is sensitive to depth, location and timing.

The [DSM2 QUAL table](guarded-pairs.csv) covers just three shared 2026 dates, October 3 and 18 and November 2. Select the ordinary case (`ideal`), the delayed-onset adjustment (`ramp`) and the entire matched duration (`whole`). The local adjustment had smaller error at 21 of 21 site starts, averaging 828.30 against 859.41 µS/cm. Five better matched sites gave 585.49 against 616.17. The first five days gave 20 of 21. The second week gave 18 of 21.

Replace local estimates at the eight reserved sensors with their hydraulic result (`rampblind`) and that full-duration count drops to 15 of 21. Remove a day of starting history (`daygap`) and the locally adjusted count falls to 19. This is a historical comparison with different inputs, not evidence of a superior issued 14-day forecast. We retained the same transport and reported both outcomes.

A separate point-only test on four earlier CDEC dates reduced error from 400.67 to 340.75 µS/cm in [123 complete pairs](confirm-scores.csv). The April 2018 test had just ten complete pairs. The same-season interval targeted 80% coverage but covered just 43.8% there. The [site-day table](confirm-coverage.csv) weights each eligible site-day equally. Averaging the [daily table](confirm-daily.csv) instead gives each date and lead equal weight. There is no matched DSM2 run on those dates.

## Replay in an isolated working copy

Start with [the research environment](reproduce.md). Set the paths named there and the study directory as the working directory. Use single-threaded BLAS. This notebook preserves research source, launch hashes, public retrieval manifests and score tables. The raw station snapshots, full local grid, upstream historical caches and compiled dependencies are separate. Later archive revisions can change a score. Verify the source digests before using a new download. Use a fresh writable scratch folder. Preserve earlier receipts separately.

* The discharge manifests are named `discharge-archive-YEAR.json` and `flow-earlier-YEAR.json`. Restore their verified raw files in the discharge subfolder of SCR. The 2026 paired runs additionally require the original water arrays, time grid and station fractions from the earlier hydraulic reconstruction. The 19 November record ends at 332 hours. Do not extend it with a repeated final value.
* The two conductivity manifests are [the development retrievals](gauge-records.json) and [the later calendar check](confirm-records.json). Restore their snapshots under the antecedent and confirmation subfolders respectively. The forecast digests are checked before scoring. A later archive timestamp does not establish the delivery time of the historical reading.
* For the earlier hydraulic replays, retain the six complete launch directories including the warmup records, historical driver, observations and materialized predictions. They are dependencies, not part of the notebook download. A salt replay must use its matching water and archived clock. Use the earlier study's geometry and driver receipts to reject a mismatch.

Run from this directory in a copy with the matching inputs. The commands below do not retrieve observations.

```sh
set -eu
python -B clock_inputs.py checks
for y in 2019 2021; do
  python -B clock_inputs.py lock "$y"
  python -B river_mode.py "$y"
done
for y in 2019 2021; do
  python -B clock_score.py "$y"
  python -B river_score.py "$y"
done
python -B flow_compare.py
python -B mouth_seal.py 2022 2023 2024 2026 2016 2020
python -B mouth_score.py 2022 2023 2024 2026 2016 2020
python -B mouth_rollup.py
python -B confidence.py
python -B confidence_score.py
python -B confirm_trial.py run
python -B confirm_band.py
```

For the warmup integrity check, extract the periodic-face source `oscillator.py` and seven `*-meter-innovation.csv` controls from Git revision `00549266` into the repository-relative paths beneath `$SCR/inputs-copy`. The point estimate uses a different file, `point_oscillation.py`. Keep [the original checksums](readout-before.json) fixed. Never replace them with the latest run. After rerunning `exchange_restart.py` for each of the six study dates and `consistent_start.py` on its own September clock, repeat the corresponding point and score scripts using the same inputs. Run `python -B readout_replay.py verify` to compare 54 forecast records, eight controls, four score tables and one September result. The [comparison record](readout-repeated.json) gives all 67 hashes. These checks do not independently validate the observations or turn a fitted point estimate into new river physics.

For physical analogs and scale limits see [the international laboratory guide](laboratories.md).

## Is the new nonlinear approach better than the earlier three-day response?

On four matched stations with archived hydraulic warmup, a stronger comparison is available. The preceding 72 hours of estimated and measured flow together gave 117.80 m³/s against 265.82 for unadjusted modeled flow on 24 site starts. The station-only nonlinear estimate scored 232.26 on those same cases. It uses different information. A quarter blend with the unadjusted simulation scored 211.50.

A literal displacement of the predicted tide reduced the stronger reference from 117.80 to 105.67. The result was vulnerable to timestamp uncertainty and gave six more false reversals than unadjusted water. These numbers describe the point readout. A zero time integral of its difference cannot guarantee volume conservation at any junction within the simulation.

Run `python -B rotation.py` then `python -B rotation_score.py` with the same isolated hybrid extension used by `current.py` and its earlier 2026 trials. The [score summary](rotation-rollup.csv) distinguishes the raw solver, the three-day estimate and changes relative to each. The [turn counts](rotation-timing.csv) include time perturbations. Earlier pre-start intervals are kept separate and were already examined in prior work.

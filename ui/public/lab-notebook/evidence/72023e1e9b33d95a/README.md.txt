# Where a pressure correction helps in the Delta

Across 17 gauges and six historical starts, the mean water-level RMS error fell from **0.5981 to 0.5710 ft**, a 4.53% reduction. Each gauge improved when averaged across starts. Two dates got worse. The pressure intervention remains under study.

## Six matched pairs of network runs

The two simulations in each pair begin with exactly the same hydraulic state. Both forecast Martinez water level from the last seven days and the earlier astronomical tide. One also uses one [previously locked ECMWF forecast](../delta_single_run_weather_20261231/README.md) to impose the atmospheric pressure response. All other inputs remain unchanged. Pressure data courtesy of [Open-Meteo](https://open-meteo.com/en/docs/single-runs-api) and ECMWF. Historical observations came from [California DWR](https://cdec.water.ca.gov/). These gauge matches use the [same quality and clock checks](../delta_sugar_phase_20261231/README.md) as earlier work.

The first five historical archives prescribe measured future levels. We replaced those measurements in *both* arms. These results therefore cannot be compared directly to the prior observed-tide experiment or attributed to a change in relative skill versus DSM2. This study tests the effect of the tide forecast under otherwise identical, conditional historical inputs.

| Group | Gauges with support | Paired starts by site | Original RMS | Pressure RMS |
|---|---:|---:|---:|---:|
| Original southern stage panel | 6 | 36 | 0.6910 ft | 0.6606 ft |
| Mallard Island and Rio Vista | 2 | 12 | 0.4663 ft | 0.4432 ft |
| Additional stage panel | 9 | 54 | 0.5654 ft | 0.5397 ft |
| Sugar Cut flow | 1 | 4 | 130.12 cfs | 129.34 cfs |

Water levels have 135,806 paired measurements over 102 station starts. Each start at each gauge carries equal weight. Sixty-nine improved. Fifty-six improved by over 5% and ten worsened by over 5%. Mean-removed error fell from 0.3451 to 0.3311 ft. Rising-level error fell from 0.5957 to 0.5584 ft and falling-level error from 0.5795 to 0.5637 ft. These subsets use the sign of the measured change between valid 15-minute neighbors. They do not indicate local flow direction.

| Start | Stage improvement |
|---|---:|
| August 19 | 4.97% |
| September 3 | −1.67% |
| October 3 | 6.73% |
| October 18 | 6.31% |
| November 2 | −3.86% |
| November 19 | 10.54% |

Nine of the ten losses over 5% occurred on November 2. The largest absolute increase came at Middle River at Undine Road, +0.0537 ft. The other loss was at Mallard Island on August 19. A better incoming tide can add to an existing local error. Do not switch off a treatment on specific dates after seeing the observations.

The [additional CDEC panel](field.json) includes Antioch, Liberty Island, Middle River, San Joaquin and west Delta reaches. Cache Slough at Liberty Island has no accepted stage readings in these requests and remains unscored. Every site must have 24 paired readings and 80% of distinct elapsed hours within a start. The added gauges are within 200 m of a candidate modeled channel and have a NAVD88 reference in their station metadata. They still require local datum and bank checks. The two previously studied route gauges have larger lateral assignment errors. Keep them separate. [All site scores](gauge-errors.csv) retain counts and harmonic timing even when changes are small.

The Sugar Cut comparison covers 4,449 readings in four qualified starts. Two improved and two worsened. None changed by over 5%. Pressure alone has not settled the tidal-flow problem.

## Hydraulic checks and limitations

* Both arms preserve all earlier channel, boundary, floodplain and opening states through issue. Each uses the original five-minute solver and rule timing. All channel volumes were nonnegative and relative channel continuity residuals under 0.000001.
* Among 26,703,264 paired end-step flow values, 346,757 changed sign. Of 24,057,820 where both magnitudes exceeded or equaled 1 m³/s, 48,134 changed sign (0.20%). This is a response to changing forcing. It is not a measurement of real-world reversal error. Across the six starts mean absolute discharge changes ranged from 3.67 to 7.78 m³/s and mean absolute channel-volume changes from 7,203 to 28,042 m³.
* All 553 channel identifiers are retained in [the per-channel diagnostics](channel-changes.csv), including the two separately identified river extensions. Two initial validation attempts incorrectly treated the mixed names as a numeric array. Those outputs were discarded. The final run compares typed labels directly and stores them as JSON strings. Signed-zero behavior can affect unfiltered counts.
* The November 19 pressure run reproduced the prior full hydraulic digest. Interpolating by sample number instead of the original epoch seconds changed a level by 4.44 × 10⁻¹⁶ m. Repeating the original time arithmetic recovered identical states. The reconstructed seven-day control retains unrounded tide predictions. The original DSS version rounded them. The largest resulting differences at the six southern sites were below 0.0006 ft in stage and 0.241 cfs in local flow.
* [Detailed receipts](network.json) retain the original state hashes, continuity checks, all station-start summaries, and the separate calculation of shape and bias. Salt transport needs its own assessment.

## Reproduce

Load the [previous study environment](../delta_barrier_clock_20261231/README.md), including the historical solver and original source manifests. Use fresh private output directories. Never replace an earlier observation receipt.

1. For an independent acquisition run `python additional.py MAPS WORK`. This experiment uses 120 earlier response files and their original hashes.
2. Run `python transmit.py STORE INPUTS WEATHER WORK/aligned CASE` for each of `aug19 sep03 oct03 oct18 nov02 nov19`. WEATHER is the earlier initialized forecast study directory.
3. Run `python network_check.py SUGAR PHASE BARRIER WORK WORK/aligned RESULTS`. Compare the three output files and [station matches](field.json).

# Does the earlier suspended sediment actually survive the join?

Holland Cut looked much better in the [earlier experiment](../delta_holland_supply_20261230/README.md) after repeating twelve tides before initialization. But attaching the resulting concentrations to different water volumes added 929 and 403 tonnes on two dates and removed 436 tonnes on the third. Did that explain the result? We tested two ways of retaining the mass and then replaced the repeated tide with an overlapping older simulation. The last test brings the recorded boundary inputs forward to the join wherever the archive supports it.

## How we checked

Use the [transfer rules](plan.md) and [inlet rules](recovery.md). All tests retain the earlier 100 m terrain pressure treatment and depth-based direction after issue. Neither route is adjusted in response to observations. The preceding trajectory uses the original archived water and transport, including ordinary mixing. No verification station provides a source value. These historical input archives may contain later revisions.

The three replays start October 18 at 08:00 UTC, November 2 at 08:00 UTC and November 19 at noon UTC in 2026. The first two run for 336 hours and the last for 332. All error values below are in estimated mg/L. The five checking stations use turbidity converted to a suspended sediment estimate. Conversion error, sensor representativeness and equipment outages matter. Lower errors against these estimates do not establish agreement with physical sediment samples.

Compare every candidate on the same available observations. Average dates equally within each site, then sites equally. Require smaller mean absolute error and root mean square error for Holland on every eligible date and smaller squared deviations from observations after removing the means in supported 25-hour blocks. Require both aggregate errors to fall overall, in each week and at the other four sites combined overall. Reject any increase above 1% in either full site-period error. A method must also clear these tests against the original and direction-only treatments. Keep the last Holland reading as a separate comparison. In [summary.json](summary.json), the extra comparisons against individual trials are diagnostic. The number of required date passes is the number of eligible dates for that table.

## Keep every compartment's inventory

Each wet cell receives its earlier concentration multiplied by the ratio of the old water volume to the new volume. Apply the same rule to every pool and basin cell. Retain all sediment on the bed. A dry destination with positive suspended mass stops the test. A dry destination with no mass starts at zero. Copy concentrations at volume-free nodes for the next mixing step. As a control, scale every concentration by the same factor to keep only the total suspended mass unchanged. This allows a nonphysical redistribution measured as half the sum of the absolute local mass changes.

The local calculation transfers no measurable mass between cells. The global alternative moves 172, 145 and 299 tonnes. Conservation does not fix the stage reset. The sum of absolute changes in water volume is 106.4, 35.4 and 85.8 million m³. On the last date the maximum concentration over all compartments jumps from 81 to 147 mg/L in the local calculation.

### All 17,745 pairs

The three date columns show Holland root mean square error. The last three show the five-site mean absolute error, five-site root mean square error and the same latter measure at the four other sites. Extra digits distinguish the calculations.

| Start method | Oct 18 | Nov 2 | Nov 19 | Five absolute | Five RMS | Other four RMS |
|---|---:|---:|---:|---:|---:|---:|
| Paired control | 1.7910 | 3.7630 | 3.1128 | 3.5008 | 6.2600 | 7.1027 |
| Copy concentrations | 0.9044 | 1.9534 | 1.9355 | 3.4579 | 6.2202 | 7.3758 |
| Keep local mass | 0.8741 | 1.9207 | 1.9427 | 3.4578 | 6.2177 | 7.3774 |
| Keep global mass | 0.8705 | 1.9156 | 1.9941 | 3.4603 | 6.2204 | 7.3772 |
| Hold last Holland reading | 0.5564 | 0.8228 | 0.5063 | — | — | — |

The local transfer preserves the improvement at Holland. The earlier mass error cannot account for most of it. But mean absolute error at Rio Vista on November 2 rises 42.9% against the paired control. Neither method passes.

## Use earlier water on the correct clock

Only the latter two dates have earlier verified runs with active suspended inputs. The October 3 source archive lacks these inputs. For November 2 use October 18's archive from October 11 08:05 through October 26 08:05 UTC. For November 19 use November 2's archive from October 26 08:05 through November 12 08:05 UTC. These are 15 and 17 days of earlier simulated water. The November 19 water archive starts at 08:00 UTC despite the noon issue. The 05-minute timestamps are the first inventory records in this transport driver.

Require the transfer instant to coincide exactly with the start of the new transport state, with no skipped or repeated step. Require matching identifiers, channel geometry, cell allocation, boundary and opening topology, external connections and identical basin definitions. Early validation attempts incorrectly treated channel data as a rectangular array and assumed there were no basins. Both stopped before transport. The final comparisons check each nested sequence and the complete serialized basin objects.

The sum of absolute volume changes is now 79,357 and 67,487 m³. The remaining difference means these are two simulations joined at one instant, not one hydraulic solution. The full-interval tests start from the earlier standard uniform seed. The short controls instead start 149 hours before the same join, initialized from the three inlet concentrations at that time. These original inputs repeat a 25-hour mean after the earlier issue.

### Update the inlet records

The supplementary input files hold the mean of the preceding 25 hours after the earlier issue. Replace only those held values with eligible time-limited observations. The archive may contain later revisions, and both windows include such records. Use the configured Freeport and Mossdale turbidities converted through the existing relations. At Benicia Bridge use the average of the two suspended sediment sensors only when both are supported. The table covers the whole post-issue portion of each earlier interval, before taking a 149-hour subset for the short controls.

| New issue | Quarter-hours | Direct Freeport | Direct Mossdale | Direct Benicia upper / lower | Remaining Benicia gaps |
|---|---:|---:|---:|---:|---:|
| Nov 2 | 768 | 760 | 192 | 529 / 763 | 239 |
| Nov 19 | 960 | 956 | 240 | 953 / 954 | 0 |

Use the existing interpolation for gaps up to six hours. Both river inputs cover the whole interval after interpolation. Keep the held sea value across the 239 remaining gaps. The last reading used in each case precedes the join by five minutes. Extend that last grid value to the join. The sea concentration discontinuities shrink from 16.81 and 10.88 mg/L to 0.72 and 0.43. A smoother join is no guarantee that the gauge errors improve. The short interval now also starts from a different uniform concentration. A separate fixed-seed run preserves the original 11.84 and 13.81 mg/L starts while allowing the same updated inflows.

### Common November support of 12,383 pairs

| Start method | Nov 2 | Nov 19 | Five absolute | Five RMS | Other four RMS |
|---|---:|---:|---:|---:|---:|
| Paired control | 3.7630 | 3.1128 | 3.7852 | 6.3795 | 7.1148 |
| Synthetic tides with local mass | 1.9207 | 1.9427 | 3.6458 | 6.2393 | 7.3163 |
| Full preceding trajectory | 0.8920 | 1.1494 | 3.6688 | 6.2147 | 7.5132 |
| Preceding 149 hours | 1.0318 | 1.4588 | 3.5911 | 6.1706 | 7.4019 |
| Full with updated inlets | 0.8915 | 1.1510 | 3.6473 | 6.1977 | 7.4918 |
| 149 hours with updated inlets and seed | 1.1493 | 1.6656 | 3.5495 | 6.1413 | 7.3248 |
| 149 hours with updated inlets only | 1.0295 | 1.4592 | 3.5745 | 6.1577 | 7.3860 |
| Hold last Holland reading | 0.8228 | 0.5063 | — | — | — |

## What changed the result?

Using the earlier water greatly improves the Holland mean. On November 2 the paired model averaged 4.86 mg/L at Holland against a proxy average of 1.67. The full preceding trajectory gave 1.60. But the same model was already low at Rio Vista, averaging 6.21 against 8.03. With the preceding trajectory it fell to 2.78, and mean absolute error rose 82.7%. Updating the inlets left the Rio Vista average near 2.78 and raised that error 82.9% over the paired control. A more continuous inlet history did not resolve this conflict.

Refreshing the full interval reduces five-site error from 6.2147 to 6.1977 but increases November 2 mean absolute error at MAL by 2.14% versus that interval with held inputs. In the 149-hour comparison, the mean Holland error across dates goes from 1.2453 with held inputs to 1.4074 with updated inputs and a recomputed seed. Retaining the same seed with the updated inputs gives 1.2444. The seed change accounts for almost the entire difference at Holland. The improved five-site average masks a 16.1% mean absolute error increase at Holland on November 2 when both inputs and seed are renewed.

All sixteen new transport replays preserve suspended mass at the join within 3 × 10⁻¹⁶ relative error. Each segment's relative budget discrepancy remains below 10⁻⁷. No trial beats holding at Holland, and no new trial passes the broader error criteria. Keep these as diagnostics. A useful next check is whether the Sacramento supply measured at Freeport can support Rio Vista after transport, settling and bed exchange. Compare both instruments' turbidity calibrations and represented depths before changing the supply or selecting different behavior for individual reaches.

## Reproduction

Use the [earlier supply setup](../delta_holland_supply_20261230/README.md) for trusted W, LOWER and OBS archives. SUPPLY is its output directory with the paired and cycle controls. DB is the verified local observation archive from the [boundary study](../delta_heat_mud_20261230/results.json). Use an empty OUT directory. Run here with the matching native solver and one numerical thread per process. The analysis files contain aggregate results and integrity checks only. Never deserialize untrusted archives.

```sh
export PYTHONPATH="$PWD/../delta_holland_supply_20261230:$PWD/../delta_franks_coupled_20261230:$PWD/../delta_franks_219_20261230:$PWD/../delta_franks_ports_20261230:$PWD/../delta_franks_loop_20261230:$PWD/../delta_franks_channels_20261230:$PWD/../delta_franks_momentum_20261230:$PWD/../delta_franks_routes_20261230:$PWD/../delta_franks_arms_20261230:$PWD/../delta_franks_width_20261230:$PWD/../delta_franks_edge_20261230:$PWD/../delta_franks_shelf_20261230:$PWD/../delta_holland_paths_20261230:$PWD/../delta_holland_mud_20261230:$PWD/../delta_mud_clock_20261230:$PWD/../delta_turner_maps_20261230:$PWD/../delta_heat_mud_20261230:$PYTHONPATH"
mkdir -p "$OUT"
for d in 10-18 11-02 11-19
do
    python remap117.py "$W" "$LOWER" "$OUT" "$d" local global
done
for d in 11-02 11-19
do
    python remap117.py "$W" "$LOWER" "$OUT" "$d" history matched
    python refresh117.py "$W" "$LOWER" "$OUT" "$DB" "$d"
    python fixed117.py "$W" "$LOWER" "$OUT" "$DB" "$d"
done
python bench117.py "$OUT" "$SUPPLY" "$OBS" "$OUT" renewed short fixed
cmp results.json "$OUT/results.json"
cmp summary.json "$OUT/summary.json"
python selftest117.py
```

[Full station scores, pressure checks, node fluxes, source support and balances](results.json) include changes defined as control minus intervention. The scores use the same sparse observations and raw outliers throughout. The bed field in each new closure reports the change since the join. The separate final bed field includes the inherited stock.

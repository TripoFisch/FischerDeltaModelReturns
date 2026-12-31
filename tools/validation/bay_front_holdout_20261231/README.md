# An earlier week confirms missing freshwater supply, with a smaller gain in timing

When we estimated salt without the local gauge, including the incoming Delta water cut the regional error from **3.98 to 1.83 psu**. Most of the gain came from knowing the salt concentration upstream. Letting older measurements influence the mean added only 0.0012 psu of improvement. No restart lost every recent upstream gauge during the test.

**Decision.** Retain the joined network as a hypothesis for a new independent trial. Reject the proposed transfer as an operational replacement. It worsened three-hour changes by more than 5% at China Camp, Pier 15, Benicia and Dumbarton Bridge. At the sites where earlier operational forecasts were available, those forecasts also beat the reconstruction.

[Station results](STATIONS.md) · [Registration](PLAN.md) · [Delay registration](DELAY.md) · [Earlier method and geometry](../bay_front_transport_20261231/README.md)

## Test conditions

Twelve twice-daily starts beginning 9 December at 00 UTC ended on 14 December 2026 at 12 UTC. Each covered the following 48 hours. Daily Delta outflow at DTO fell from about 171 to 115 cubic metres per second across the test period through 16 December. We used the outflow series to select changing conditions and did not feed it into any prediction. These dates were outside the original December 19–30 evaluation and the December 17 onward daily graph test. Earlier model studies and the later starts' input history used some of these dates. This is a new target period for the front hypotheses, with no claim of an untouched season.

We withheld each target location together with all its instruments, and never trained on either independent site. Pier 15 and Pier 17 were withheld together. All donor measurements were taken and received before each start. Earlier issued station histories also had to pass the publication and digest tests. Seventeen upstream gauges connected through the same 22 native crossings as in the first study. Raw numerical levels were timestamped before each restart but the original retrieval times are unknown. Unadjusted quality fields from this archive begin December 17. The shoal anomaly test therefore has no evidence here.

## Salt concentration and arrival

We scored 2,655 distinct hourly readings at 15 gauges and 2,604 changes over three hours within one lead day. The earliest eligible forecast counts once per station time. Each gauge has equal weight in the regional mean squared error. The following table gives root mean square errors in psu. Each qualifying 24-hour window contributes its strongest three-hour rise and fall, with 380 changes above threshold. Successive windows begin 12 hours apart and overlap.

| Signal | Salt error | Change error | Within three hours | Missed |
| --- | ---: | ---: | ---: | ---: |
| Bay donors only | 3.976 | 1.325 | 273 | 18 |
| Shift tides to local pressure phase | 4.006 | 1.344 | 277 | 17 |
| Pass the entire upstream signal | 1.794 | 1.250 | 268 | 25 |
| Suppress the upstream tide | 1.795 | 1.252 | 264 | 29 |
| Upstream background and local pressure phase | 1.829 | 1.338 | 278 | 17 |
| Also admit the older de-tided background | 1.827 | 1.338 | 278 | 17 |

The last method reduced salt error at 11 sites. Relative to Bay-only interpolation, Antioch went from 10.818 to 1.513 psu, Collinsville from 6.038 to 1.391 and Mallard Island from 4.708 to 1.491. Regional error fell in both halves of the test and both lead days. Restricting starts to midnight gave 3.812 and 1.809 psu. But every one of the 30 quiet sign-windows still produced a false alarm. Both independent gauges were worse in absolute salt and three-hour change. Passing the entire upstream signal did better on average salt error and worse on missed events. It cannot replace the other methods without a cost.

## Two gauges on the same mesh face

The two pier coordinates are about 77 m apart. Both project inside the wet triangle with vertices 3783, 1023 and 3970. The geometry gives Pier 15 weights of 6%, 72% and 21% and Pier 17 weights of 30%, 64% and 5% after rounding. At shared node 1023 the mesh bed depth is 12.89 m. Interpolation gives 13.79 and 13.55 m, respectively. These depths describe the model bed. They do not establish sensor depth, flow around the pier piles or actual bathymetry at either intake.

We compared each instrument at its own time. For paired differences we matched Pier 15 at 17 minutes past with Pier 17 at 15 minutes past. The latest background method gave these errors in psu.

| Measurement | Cases | Shared node | Separate triangle weights |
| --- | ---: | ---: | ---: |
| Pier 15 | 179 | 0.8030 | 0.8031 |
| Pier 17 on the hour | 180 | 0.4638 | 0.4636 |
| Pier 15 minus Pier 17, two minutes apart | 179 | 0.5751 | 0.5763 |

The change in position did little. The triangle still cannot resolve the measured difference. The two-minute time offset, instrument heights, conductivity conversion and unresolved local flow remain competing explanations. The result gives no basis to call either instrument faulty.

## Original forecasts and persistence

For each restart we retained the last available original publication within 12 hours, verified its issue, capture and release times, and used only target times later than both starts. Issues preceded the reconstructions by 105 to 285 minutes. The comparison is contextual because the operational forecasts have different data access. We did not replace any prior forecast or holding. Persistence means the last measured reading stored for that same issue within its six-hour limit. Where unavailable the holding comparison stays empty.

| Site and common support | Readings | Originally issued | Reconstructed | Persistence |
| --- | ---: | ---: | ---: | ---: |
| China Camp | 172 | 2.318 | 3.275 | 1.697 |
| Pier 15 | 174 | 0.399 | 0.807 | Unavailable |
| Antioch, regular sensor | 175 | 0.614 | 1.601 | See matched subset |
| Antioch, with prior holding | 151 | 0.641 | 1.531 | 1.101 |

The Bay references are the original live salinity series. Antioch uses the archived Sturgeon Delta series and converts the regular conductance value to salinity, excluding the bottom sensor from this part. Earlier forecasts were interpolated only between valid adjacent predictions within an hour. Measurements were never interpolated. These numbers cannot be read as a competitor result or a complete 14-day assessment.

## Artificial delays

This separate stress test deliberately hid real, recent Delta publications. Its outcomes reuse the week already scored. For the fixed older-mean rule the required 16-hour span in the 25 hours before restart limits the age of the latest reading to nine hours. We tested two responses for late measurements. One ends the 25-hour residual window at the most recent observation. The other uses the intercept from a 14-day tidal fit. Both exclude information older than 12 hours at the newest reading, allow no old tidal wave into the prediction and preserve the 70% history requirement.

| Hours of releases hidden | Strict | Earlier rule | Window ending at latest reading | Fortnight intercept |
| --- | ---: | ---: | ---: | ---: |
| 0 | 1.829 | 1.827 | 1.824 | 1.824 |
| 3 | 2.068 | 1.964 | 1.824 | 1.824 |
| 6 | 3.955 | 3.717 | 1.826 | 1.825 |
| 9 | 3.955 | 3.955 | 2.495 | 2.495 |

With six hours of publications hidden, the strict rule lost every fresh-side donor on all 12 starts. The earlier rule lost them on eight. The recentered and intercept variants retained some support on all twelve. With nine hours hidden they each lost six starts. They cannot fill a prolonged data outage. A future test should follow actual interrupted publication under rapid river changes and resolve the sensor support at the piers before trying a more detailed bank model.

## Verification

Run `python -IB tools/validation/bay_front_holdout_20261231/checks.py` with the standard library to verify the receipt chronology, aggregate scores, spatial support and station table. The `methods` arrays in `results.json` and `stress.json` identify each column. The `issued` arrays give original, reconstructed and, where available, matched persistence errors. `forecast.json`, `prior.json` and `delay.json` contain metadata and hashes only. No individual time series are included.

For a private replay, follow the [same data layout](../bay_front_transport_20261231/README.md) as the earlier experiment. The numerical level archive must begin by November 25 at 00 UTC. Use a new empty directory for `PRIVATE`. All primary data inputs, including the publication ledger, are read-only. Only the independent vectors and receipts are written.

```sh
cd "$ROOT/model"
V=tools/validation
P="$V/bay_front_holdout_20261231"
export PYTHONPATH="$P:$V/bay_front_transport_20261231:$V/bay_exchange_boxes_20261231:python:.:$PYTHONPATH"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 RAYON_NUM_THREADS=1
for script in forecast prior review delay stress audit
do
    python -BPs "$P/$script.py" "$ROOT" "$PRIVATE" || exit 1
done
```

The final audit reproduced 180 withheld forecasts, 36 prior issue series, 720 delayed forecasts and both score files in memory. It confirmed the zero-delay controls exactly and checked the two distinct pier clocks. No earlier or future sealed experiment was changed.

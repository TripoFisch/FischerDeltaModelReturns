# Why the salinity ranking changed

**The original seven observations and every score on their fixed support are unchanged.** The shift from seven to nineteen supplemental-baseline pairs is entirely explained by twelve newly available station-time cells. There are no lost cells, accepted-value revisions, QA changes, refits or altered predictions.

| Supplemental baseline comparison | Pairs | Free / native MAE | Once initialized | Persistence | 24 h repeat | 25 h mean |
|---|---:|---:|---:|---:|---:|---:|
| Original support, either vintage | 7 | 368.288 | 372.054 | 405.571 | 303.429 | 227.758 |
| Added cells only | 12 | 261.689 | 284.564 | 1,854.167 | 367.417 | 2,007.612 |
| Expanded support | 19 | 300.962 | 316.797 | 1,320.474 | 343.842 | 1,351.876 |

MAE is in µS/cm. Free and native predictions coincide on these cells. The 25-hour mean remains best on the fixed original seven pairs; free/native rank first on the expanded nineteen. This is a change in the observations contributing to the aggregate, not a change in the model.

![Support expansion changes the aggregate ranking](evidence/support-expansion.png)

## Exactly what became available

| Added support | Cells | Stations / exact UTC stamps |
|---|---:|---|
| Previously represented stations, already elapsed | 3 | OBI, CSE, ANH at 03:45 |
| Previously represented stations, newly elapsed | 3 | OBI, CSE, ANH at 04:00 |
| New stations, already elapsed | 5 | PCT at 03:15, 03:30, 03:45; MDM and JER at 03:15 |
| New stations, newly elapsed | 1 | PCT at 04:00 |

Eight additions were delayed readings for already-elapsed targets; four were newly elapsed. Six formerly missing `-9999` values became accepted observations, two accepted rows appeared at previously absent stations, and four accepted rows were newly requested elapsed timestamps. All accepted flags remained blank under the same QA rule. The retained normalized diff contains 30 source-row changes, including still-missing rows and origin rows that do not enter scores; those are not 30 new verification pairs.

The older capture was received at 03:57:09 UTC, with a 03:45 cutoff. The deployed v2 capture was received at 04:24:41 UTC, with a 04:15 cutoff. Its latest accepted timestamp is **04:00 UTC**: only **15–60 minutes of lead** are represented. Five target timestamps / 40 station-times have elapsed, but only 19 observations are accepted. PPT remains unsupported. There are **1,263 pending target timestamps / 10,104 station-times** within the frozen horizon and no qualifying daily mean.

## Port Chicago explains most of the baseline-error increase

PCT contributes four of the twelve new cells. Its observed EC falls from **11,323 to 10,323 µS/cm** over 03:15–04:00 UTC. The unchanged pre-origin persistence value is **15,276**, and the unchanged 25-hour mean is **16,145.135**. The frozen free/native predictions are **11,238.930 → 10,784.524** on those same four cells.

| Site | Pairs | Free / native MAE | Once initialized | Persistence | 24 h repeat | 25 h mean |
|---|---:|---:|---:|---:|---:|---:|
| OBI | 4 | 33.890 | 47.153 | 6.000 | 25.250 | 6.602 |
| MDM | 1 | 41.912 | 40.235 | 3.000 | 12.000 | 2.856 |
| PPT | 0 | — | — | — | — | — |
| PCT | 4 | 236.964 | 318.344 | 4,473.250 | 694.750 | 5,342.385 |
| CSE | 4 | 871.644 | 760.671 | 1,161.000 | 471.750 | 373.852 |
| EMM | 1 | 225.053 | 198.071 | 87.000 | 261.000 | 235.124 |
| ANH | 4 | 181.676 | 305.920 | 566.250 | 345.500 | 586.240 |
| JER | 1 | 154.623 | 52.487 | 173.000 | 111.000 | 211.351 |

PCT accounts for **71.3% of persistence's total absolute error** and **83.2% of the 25-hour mean's total absolute error** in the nineteen-pair comparison. All stations remain included; these contributions explain the aggregate rather than justify excluding a site. Good baseline performance at OBI and MDM, and the mean's advantage at CSE, remain visible.

Initialization still worsens overall MAE relative to free by **15.835 µS/cm**. It worsens OBI, PCT and ANH, while improving MDM, CSE, EMM and JER on their very small supports. Western nine-pair MAE is free **517.721**, once **501.570**; interior ten-pair MAE is free **105.880**, once **150.501**. These mixed results do not warrant a candidate change. Storm outcomes and later leads are still unassessed.

## Original baseline capture stays separate

The original baseline version expands from two to four **ANH-only** pairs. Its fixed old two-pair values are unchanged. On four pairs, free/native MAE is **181.676**, once initialized **305.920**, persistence **801.250**, 24-hour repeat **345.500**, and 25-hour mean **433.843 µS/cm**. Those baseline values differ from the supplemental capture and must not be merged into its nineteen-pair comparison.

The retained full T04 score reports contain every station/lead panel and **63 original / 252 supplemental overlapping harm records**. The support-accounting diagnostic additionally retains all **709 harms across its overlapping partitions and regional panels**, independently checked; these are not independent event counts. The diagnostic audit passed **3,379 scalar checks**, 220 panels and all capture-member hashes. Five focused tests pass.

The finite verifier is installed from merged main 0947a502. The preceding sections preserve the original T03/T04 analysis; the next section reports its subsequently completed scheduled run. No service settings, forecasts, baselines or prior evidence were changed.

## Actual scheduled 05:05 UTC capture

The installed timer triggered at **05:05:00 UTC** and completed successfully. Its HTTP receipt is timestamped **05:05:00**, cutoff **05:00**, with **39 accepted observations**. All earlier seven and nineteen accepted values remain unchanged: **zero lost cells and zero accepted-value revisions**. Source, plan, methods, QA and frozen prediction identities still match. The next scheduled run was 06:05 UTC at the 05:05:32 inspection.

| Supplemental comparison | Pairs | Free / native MAE | Once initialized | Persistence | 24 h repeat | 25 h mean |
|---|---:|---:|---:|---:|---:|---:|
| Fixed original support in T05 | 7 | 368.288 | 372.054 | 405.571 | 303.429 | 227.758 |
| Fixed T04 support in T05 | 19 | 300.962 | 316.797 | 1,320.474 | 343.842 | 1,351.876 |
| Twenty additions since T04 | 20 | 156.224 | 134.590 | 493.250 | 152.700 | 373.945 |
| Expanded T05 support | 39 | 226.738 | 223.358 | 896.256 | 245.821 | 850.373 |

Once initialized now has the lowest aggregate MAE by **3.380 µS/cm**, but it still worsens both fixed earlier samples. This second ranking change again comes entirely from newly available support. It is not evidence that the frozen prediction itself improved, and it does not justify promotion from this small correlated sample.

Of the twenty additions, **fifteen are delayed readings at targets already elapsed at T04's cutoff**: MDM, EMM and JER at 03:30, 03:45 and 04:00; OBI, MDM, CSE, EMM, ANH and JER at 04:15. The **five newly elapsed readings** are OBI, CSE and ANH at 04:30, then OBI and CSE at 04:45. No new station enters. All fifteen changed old source rows replace unavailable placeholders with accepted values; the other 24 added raw rows include still-unavailable targets, so raw changes are not interchangeable with score-pair counts.

| Site | T05 pairs | Latest accepted UTC | Free / native MAE | Once initialized | Persistence | 24 h repeat | 25 h mean |
|---|---:|---|---:|---:|---:|---:|---:|
| OBI | 7 | 04:45 | 39.264 | 51.384 | 11.857 | 20.857 | 6.800 |
| MDM | 5 | 04:15 | 43.698 | 41.328 | 4.600 | 11.000 | 1.313 |
| PPT | 0 | — | — | — | — | — | — |
| PCT | 4 | 04:00 | 236.964 | 318.344 | 4,473.250 | 694.750 | 5,342.385 |
| CSE | 7 | 04:45 | 595.502 | 498.726 | 1,591.429 | 476.714 | 775.931 |
| EMM | 5 | 04:15 | 258.420 | 233.499 | 142.800 | 223.600 | 179.324 |
| ANH | 6 | 04:30 | 179.571 | 302.918 | 659.667 | 294.167 | 679.656 |
| JER | 5 | 04:15 | 172.709 | 79.030 | 228.600 | 77.400 | 266.951 |

Western 16-pair MAE is free **400.529**, once **370.747**. Interior 23-pair MAE is free **105.839**, once **120.826**, with the **24-hour repeat better at 102.304**. Initialization still harms OBI, PCT and ANH. PCT has no added accepted reading since T04. Every station and lead panel, including unsupported panels, is retained with all **72 original / 267 supplemental harms**. The original baseline version remains separate: six ANH-only pairs, MAE free/native **179.571**, once **302.918**, persistence **894.667**, repeat **294.167**, mean **527.259**.

Only **15–105 minutes of lead** are observed. Eight target times / 64 station-times have elapsed, leaving 25 unavailable observations within that elapsed grid. **1,260 target times / 10,080 station-times remain pending.** There is no qualifying daily mean, later-lead result or classified storm outcome. The 19-hour shortfall from a full 14-day horizon remains.

The full raw/scalar T05 audit passed **32,103 checks**. Separate T03/T05 and T04/T05 audits passed **3,752 / 3,607 checks**, respectively, including all fixed-support metrics, exact partition masks, revisions and **770 / 715 overlapping diagnostic harms**. These panel and harm totals are not independent samples. All prior scientific receipts remain byte-for-byte retained.

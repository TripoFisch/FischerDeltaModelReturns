# Where can a tide forecast stand in for a missing salt gradient?

**The gauges contain useful predictive information about salt. Most remaining current error has a different cause.** In the short Bay record, a four-tide forecast of specific conductance beat the last reading at 13 of 13 sensors. The same method won at 7 of 13 eligible Delta sensors. An experiment that weakened the tide correction where the tide explained little improved that to 8 of 13. Neither result warrants switching a whole model.

A meter forecast estimates what an instrument will report. It does not tell us how much salt crosses a section. This study leaves the operational solver and public scorecard unchanged. Next, test the bounded predictor in advance with the period, receipt times, comparison methods and runs sealed before measurements arrive. Keep the hydraulic baseline and verify that any use of the predicted salt at an inlet helps farther inland.

## A physically different section

The calculation allows the surface and bottom to flow differently in each of a deep channel and one or two shallower margins. Buoyancy acts on the slope of the water density measured by neighboring USGS gauges. The layers exchange momentum according to the amount of shared wet face, the bed slows the bottom layer, and the Earth's rotation turns moving water. A single additional pressure impulse restores the prescribed through-flow and cross-flow at every step. Local pressure adjustment preserves the total transport inherited from the archive. This alone cannot repair a bias in that total.

The starting point is the [Bay profiles and depth survey](../bay_current_layers_20261231/README.md). See [the physical motivation](PLAN.md), [the four-layer calculation](PRESSURE.md), [lateral density exchange](FRONT.md) and [the separate banks](BANKS.md). The common interval is 5 November at 02 UTC to 16 December 2026 at 22 UTC. After seven days for spin-up, use each two-hour current observation paired with the required gauge information. Errors below are the root mean square length of the horizontal vector difference in cm/s. Smaller is better. N is the number of matched times at the real-time bin. The last column uses the same four-layer method as the preceding Sturgeon column.

| PORTS meter | N | NOAA mean | Sturgeon mean | Sturgeon with friction and rotation | Sturgeon with density too | NOAA with density too |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Martinez | 339 | 25.049 | 24.911 | 22.117 | 21.970 | 21.688 |
| Southampton Shoal | 345 | 13.960 | 15.770 | 16.493 | 16.436 | 14.451 |
| Oakland Outer | 28 | 16.972 | 17.096 | 17.719 | 17.696 | 17.543 |
| Oakland Inner | 411 | 13.237 | 13.245 | 13.951 | 13.978 | 13.977 |

The two parent fields are a coarsened, depth-averaged NOAA analysis and the same analysis with Sturgeon's historical freshwater correction. The latter uses a centered tidal filter. The imposed gradients include measurements made during the test. These comparisons do not establish a forecast win against NOAA's operational three-dimensional model.

### What pressure changed

- Longitudinal pressure improved both northern sites in both time halves and at both section widths. The primary estimates used a continuous profile preserving both half-layer averages. The 95% paired seven-day block ranges for the nominal-width change were −0.303 to +0.002 cm/s at Martinez and −0.068 to −0.046 at Southampton. Those ranges exclude location errors, survey uncertainty and the choice of profile. Taking each layer as constant instead reversed the gains at both meters.
- At Southampton the difference between the shallow and deep bins had error 28.735 cm/s with uniform velocity, 22.365 with friction and 22.035 with pressure. This improvement in shear went with a larger primary-bin error than the unmodified mean. Near turns there were 14 directional disagreements in 224 measurements, unchanged from friction alone. At Martinez disagreements fell from 11 to 10 in 208 turn samples. Martinez scans horizontal distances. It cannot verify the vertical shear.
- In a higher-risk test, different advection in each layer built a lateral density front. Adding buoyant overturning and transverse flushing reduced Martinez primary error to 21.786, with a paired change of −0.184 cm/s and 95% range from −0.655 to +0.257. It worsened turn error from 21.182 to 21.508. The corresponding NOAA reconstruction gave 20.450 overall. The modeled lower-minus-upper density separation rose from 0.121 to 0.826 kg/m³ against a regional mean of 1.24. Those observations also contributed to the pressure input.
- At Southampton a single shallow class collapsed two opposite banks into nearly the same position as the channel. Both widths failed the minimum separation. Preserving each bank individually gave three measured depth classes, with six velocity layers in total. The combined front calculation then worsened 16.419 to 16.520 at nominal width and 17.546 to 17.759 at double width. Reversing the transverse force gave competitive results. The data do not identify the mechanism.
- The two-bank implementation reproduced the original results at all six widths in the other three sites. Across these tests the maximum transport mismatch was below 10⁻¹³ m²/s and the integrated density departure below 10⁻¹³ kg/m². The model only predicts local perturbations about the imposed mean. Neither taking the sum to zero nor conserving volume proves a tracer budget.

The nominal Martinez shelf has no measured depth flags on its shallow side and remains exploratory. See the [separate survey check](../martinez_shelf_20261231/README.md). The Alcatraz and Pier 17 gauges each supply one reading for both layers. The southern pair is a regional South Bay gradient, with neither Oakland instrument on its direct line. The direct comparisons cannot establish local density at any unsampled depth.

## How far can the pressure signal be forecast?

For [the receipt-qualified pressure experiment](HORIZON.md), use each of 42 possible starts at 12-hour intervals. Permit only readings made strictly before issue and retrieved by then. Require seven preceding days with at least 70% paired coverage and a latest observation within six hours. The earliest eligible pressure start was 26 November at 02 UTC. Every accepted start has a full 14 subsequent days on the archive clock, subject to gaps in the observed targets. Each forecast uses the preceding week alone.

Combined upper and lower density-difference error in kg/m³ follows. Verify every two hours. Each target appears once, using the earliest qualified issue covering it. The two Oakland instruments use one shared contrast. Its measurements count once.

| Seaward to inland pair | Starts | Layer readings | Last pair | Weekly mean | Four tides |
| --- | ---: | ---: | ---: | ---: | ---: |
| Carquinez to Benicia | 14 | 392 | 1.516 | 0.909 | 0.854 |
| Alcatraz to Richmond | 12 | 486 | 0.964 | 0.953 | 0.668 |
| Pier 17 to Dumbarton | 14 | 490 | 0.843 | 0.605 | 0.580 |

The fitted terms use the M2, S2, K1 and O1 frequencies. The lower-frequency and higher-frequency pairs distinguish lunar and solar tidal timing. The single lunar cycle and its subharmonic were insufficient. Counting all rolling forecasts changes the Alcatraz–Richmond values to 1.231, 0.938 and 0.589. The overlapping dates carry little independent information.

Only the pressure component was forecast using the issue clock. The velocity response still used the historical currents. At Southampton the four tides improved the conditional current result from 16.370 with the weekly mean to 16.359 cm/s. The uncorrected NOAA mean had 14.007. The 1,718 matches reuse 207 different verification times. At Martinez the corresponding change was from 22.428 to 22.414, using 246 times in 2,352 matches. A comparison to the same pressure calculation on the uncorrected NOAA velocities favored Sturgeon by 0.027 there. In the first qualified block alone that comparison favored NOAA by 0.233. Oakland Outer has only 16 distinct matched times in this window.

## What a user of a salt gauge would see

Specific conductance measures how readily the water carries electrical current at a reference temperature. It is a salt indicator. Each row below has root mean square error in µS/cm. The [individual sensor test](GAUGES.md) uses the same input-clock restrictions and verifies every 15 minutes. Use each target once, assigning it to the earliest eligible issue. San Mateo and First Mallard are separate from the three pressure pairs.

| USGS station and depth | Starts | Targets | Last reading | Weekly mean | Four tides |
| --- | ---: | ---: | ---: | ---: | ---: |
| Benicia upper | 14 | 1,956 | 6,257 | 4,113 | 2,301 |
| Benicia lower | 14 | 1,965 | 7,340 | 4,828 | 2,086 |
| Carquinez upper | 14 | 1,598 | 4,824 | 3,982 | 1,986 |
| Carquinez lower | 14 | 1,585 | 5,116 | 4,144 | 1,678 |
| Dumbarton upper | 14 | 1,964 | 1,775 | 1,346 | 957 |
| Dumbarton lower | 14 | 1,961 | 1,745 | 1,194 | 800 |
| Pier 17 | 14 | 1,964 | 985 | 806 | 598 |
| Alcatraz | 12 | 1,958 | 1,372 | 1,010 | 661 |
| Richmond upper | 14 | 1,957 | 2,795 | 2,577 | 1,610 |
| Richmond lower | 14 | 1,960 | 2,452 | 2,122 | 1,027 |
| San Mateo upper | 4 | 1,482 | 556 | 405 | 337 |
| San Mateo lower | 4 | 1,486 | 490 | 349 | 296 |
| First Mallard Branch | 13 | 1,897 | 862 | 777 | 705 |

The four tides beat both controls at every sensor. The result also holds when scoring the first eligible run alone and on the fourteenth day across runs. Day 14 at First Mallard improved from 1,206 to 853 µS/cm against holding. Across all 13 sensors the median change for distinct targets was a 51.8% reduction. Water temperature gave mixed results with the same tide fit, beating the last reading at 9 of 13 sensors. Restoring the tide around the last 25 hours' average residual improved temperature at all 13, with a median reduction of only 4.3%.

These are short, overlapping tests of a gauge forecast reconstructed from the observation store. The observations were provisional. Later revisions can replace an older stored value and its timestamp. A receipt cutoff greatly limits information from after the simulated issue, but it cannot recreate an earlier version that was erased. There was no external competitor forecast in this part of the experiment.

## Delta transfer and seasonal failures

We repeated the methods on [all CDEC specific-conductance channels](DELTA.md). Of 38 listed channels, two had fewer than 24 measurements and one reported daily. Of the remaining 35, 13 qualified under the strict receipt, cadence and target coverage rules. The others remain unscored for this test. The archive also permits a **separate retrospective stress test** on 330 qualified channel-starts, drawn from 27 spaced starts between 3 December 2025 and 2 December 2026. Those blocks do not overlap within a series. For this historical check we could enforce the measurement date only because many previous readings were loaded later.

The original additive forecast produced 888 negative values in the historical check. The [bounded alternative](BOUNDS.md) fits four frequencies to a transformed ratio between freshwater and the model's standard seawater. It estimates the recent salt background separately. The fraction of the prior week's variation explained by the four tides sets the weight of this estimate, with the remainder assigned to the last reading. This technique uses the same rule at every site. It is a candidate for further trials, conditional on these endmembers being appropriate.

The following averages give every channel one vote, first calculating its error on distinct targets. Large errors in saltier water can dominate the mean. Wins count how often the method is closer than the last reading. They are separate from error size.

| Comparison | Channels | Last reading | Four tides and wins | Bounded mixture and wins | Mixture day 14 wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| CDEC with receipts | 13 | 515 | 268 · 7 | 264 · 8 | 8 |
| CDEC historical | 35 | 1,095 | 820 · 17 | 736 · 26 | 24 |
| CDEC historical, six or more starts | 23 | 1,563 | 1,143 · 14 | 1,037 · 20 | 18 |

The day-14 counts pool only the day-14 samples available for each channel. The paired day-14 counts can differ from the full-horizon result.

At Dutch Slough (DSJ), the four-tide forecast raised the receipt-qualified error from 176 to 266 µS/cm. The bounded mixture reduced it to 172. At Grizzly Bay (GZL), the respective errors were 2,607, 908 and 1,154. In the shorter receipt-qualified record the mixture still lost at GSS, HOL, SDC, TRN and VCU. Its median channel gain was only 1.1% despite a large fall in the mean. In the historical comparison TRN worsened by 5.5%. Restricting the analysis to the 23 channels with at least six usable starts gave a median reduction of 28.1% and no loss over 5%.

Two alternatives illustrate the tradeoff. Anchoring the transformed fit to the last residual won on 29 of 35 historical channels but gave higher average error than the weighted mixture, 820 versus 736 µS/cm. Choosing a method by testing it on earlier days won on 24 and gave 739 µS/cm. The bounded rules were developed after seeing the additive failure. These are exploratory comparisons, with no independent confirmation from another season.

## Reproduction and files

Run from the repository root with the archived [profile experiment](../bay_current_layers_20261231/README.md) already prepared. The same frozen snapshot must include the measurement store at `mesh-history/store/fdmr.sqlite`, the published Bay geometry and the profile input cache at `layers219`. The archive and cache are siblings under SCRATCH. The project environment needs Python 3.11 or later, the model extension, NumPy, SciPy and rasterio. The eight reports contain aggregate checks, timestamps and scores. They exclude the underlying observation records.

```sh
set -eu
P=tools/validation/bay_buoyant_exchange_20261231
R=tools/validation/bay_current_layers_20261231
Q=tools/validation/bay_exchange_20261231
export PYTHONPATH="$PWD/$P:$PWD/$R:$PWD/$Q:$PWD/python:${PYTHONPATH:-}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=1
python -IB "$P/checks.py"
python -BPs "$P/repeat.py" "$SCRATCH/mesh-history"
```

The checks use only the supplied reports. The replay creates a temporary code-only copy of this study, runs the sources in order, verifies all eight saved outputs by SHA-256 and discards temporary files. Exact replay requires the same numerical libraries and inputs. The study records are contrast, pressure, front, banks, horizon, gauges, delta and bounds, each with a Python script and JSON output. The shared momentum equations are in exchange_modes.py. The registrations above document the decision sequence. The simulation and source forecasts use historical data within one region. A successful comparison here does not validate a new public boundary forcing.

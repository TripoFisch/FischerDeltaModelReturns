# Two independent tests in the Eastern Scheldt

**The shape and storage of the estuary mattered far more than the gate dimensions alone.** On two previously unopened Dutch gauge records, both fixed candidate layouts passed the water-level checks. The moving-flat calculation brought average error down from roughly half a metre to 11 cm. The three-inlet channel network reached 13–14 cm on the same tests.

These are 14-day hydraulic replays driven by the outside water level measured throughout each test. Neither model had to predict the ocean tide or weather in advance. Neither test encountered a gate closure. They do not establish 14-day forecast skill, current speed, storm protection or a safe operating rule.

## What changed

The [first comparison](../bay_zeeland_20261229/README.md) identified a moving shoreline with an underwater pressure grid and stage-dependent storage on the flats. The [second](../bay_scheldt_20261229/README.md) fixed three active channels and their measured profiles. The new tests reuse both arrangements exactly. Neither was selected over the other. The same 2019 bed supplies the 313.79 km² mean water area and 2.77 billion m³ volume for both representations.

We used Rijkswaterstaat’s exterior Roompot stage and measured independently just inside the barrier, at Stavenisse and at Marollegat. The [two test periods](reserved.json) were reserved before the [numerical and source freeze](freeze.sha256). A synthetic test checked timestamp gaps, quality codes and all solver paths before reading the water levels. The first 48 hours initialized the water. The following 14 days were scored at the original ten-minute instants. The final instant counts once. There are 2,017 paired observations per gauge, including both endpoints.

## Which places improved?

Figures are root mean square errors in centimetres against measured interior stage, without removing any average difference. The three gauges receive equal weight. The comparison uses 300-second calculations. The full evidence includes the separate 150-second runs.

| Scored dates, UTC | Model | Roompot inside | Stavenisse | Marollegat | Mean |
| --- | --- | ---: | ---: | ---: | ---: |
| [3–17 May 2023](stages-may-300.json) | Carry the exterior inland | 40.95 | 55.82 | 70.89 | 55.89 |
| May | Existing Sturgeon network | 18.30 | 33.55 | 112.03 | 54.63 |
| May | Same network, physical gate spans | 20.00 | 25.63 | 109.67 | 51.77 |
| May | Three-inlet channels | 9.66 | 10.95 | 21.13 | 13.91 |
| May | Two-dimensional pressure with moving flats | 11.61 | 9.42 | 12.02 | 11.02 |
| [3–17 August 2024](stages-august-300.json) | Carry the exterior inland | 36.95 | 53.47 | 63.72 | 51.38 |
| August | Existing Sturgeon network | 16.90 | 30.57 | 106.31 | 51.26 |
| August | Same network, physical gate spans | 18.09 | 23.19 | 104.06 | 48.45 |
| August | Three-inlet channels | 9.42 | 9.45 | 20.20 | 13.02 |
| August | Two-dimensional pressure with moving flats | 11.16 | 8.26 | 13.02 | 10.81 |

The biggest miss was at the eastern gauge. The three-inlet treatment gained a little more at the western gauge. The moving flats gave the lowest errors inland. Either candidate improved on both native controls at every gauge in both tests. Calling this solely the effect of wetting the flats would overstate the evidence. Channel shape, resolution of momentum and water storage differ together.

## How much confidence?

- [Agency flags](qualifiers.json) indicate 14 non-00 Stavenisse values in May and three in August. Eleven May Marollegat values were also marked 25, all before scoring. The strict panel required 00 at both the boundary and the interior point and kept 2,004 and 2,014 Stavenisse comparisons respectively. It retained every other scoring-time gauge comparison. Both candidates passed all strict and adapter comparisons.
- [May checks](test-may.json) and [August checks](test-august.json) repeated the assessment after omitting every one-day and every contiguous three-day block. Both treatments retained both native advantages. Halving the step changed individual RMS values by less than 0.10 cm. Splitting the three-inlet profiles at half spacing also passed. These checks are sensitive to short episodes but do not add independent seasons.
- The gate work, volume, wet support and timing rules passed. With no closures the leakage comparison is trivial. Peak modeled speeds at 200 m spacing were about 5.05 m/s. Earlier development runs at 100 m produced [much higher local speeds](../bay_zeeland_20261229/surface.md). No direct velocity observations entered this test. The current discrepancy remains unresolved.

## Earlier periods with missing data

The [two-site diagnosis](heldout-availability-plan.md) was registered after seeing earlier missing readings. Its results are subordinate. All three periods **still fail the original three-gauge requirement**. At Marollegat all 2,305 values were marked 25 in February 2022, and all 2,305 were marked 99 in each of the other two periods. A numerical reading with code 25 does not supply an eligible direct observation under this strict rule. We left the eastern gauge entirely out of these paired comparisons.

| Earlier record including initialization | Existing | Gate spans | Three channels | Moving flats |
| --- | ---: | ---: | ---: | ---: |
| [April 2021](test-spring.json) | 26.28 | 23.01 | 11.57 | 11.91 |
| [September 2021](test-summer.json) | 26.18 | 22.97 | 11.40 | 11.80 |
| [February 2022](test-winter.json) | 24.98 | 21.59 | 11.87 | 12.13 |

These are mean centimetre errors at Roompot inside and Stavenisse only. Keeping the failed periods separate prevents two easier western points from standing in for the largest eastern error. Retain both candidates as research comparators. Preserve the unmodified operating model pending independent verification of closure response, current speeds and forecast forcing.

[Replay guide](reproduce.md) · [Input identities](sources.json) · [Numerical checks](checks.txt)

# A channel reading and a mixed junction at Emmaton

The map places the Emmaton conductivity sensor about 270 metres upstream of the model's junction. Sampling the modeled channel there reduces error in all four periods. The measured tide still arrives about one to two and a half hours later than the model predicts. At the other two gauges the map adjustment makes the overall comparison worse.

## Sampling the same water at two locations

Errors in µS/cm after the original one-time update. Each daily error is the average absolute difference between measured and simulated daily means. Each RMS uses the actual paired quarter hours. The first point is DWR's reference at the junction. The second is the projection fixed from the local station map.

| Start | Paired readings | Daily reference | Daily projected | Daily hold | RMS reference | RMS projected | Measured tidal lag at projection |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| September 3 | 1344 | 425 | 376 | 95 | 632 | 538 | 0.85 h |
| October 3 | 1344 | 542 | 461 | 283 | 944 | 781 | 1.49 h |
| November 2 | 1344 | 608 | 551 | 1639 | 1351 | 1102 | 2.17 h |
| November 19 | 1165 | 466 | 455 | 477 | 869 | 787 | 2.55 h |

The free run also improved in all four cases. With the initial update the cell containing the projected point scored 369, 446, 537 and 452 on daily error. The point and the cell answer different questions. Choosing whichever fits best would risk treating a location error as a better forecast. The smaller changes at Antioch increased daily error in all four cases. At Port Chicago daily error rose by 744 to 1550 µS/cm. Holding still wins two of the four Emmaton tests.

## What changed within the tide

The measured M2 amplitude is only 22%, 64%, 47% and 59% of the simulated amplitude at the projected point. The original timing errors of 0.94, 1.61, 2.35 and 2.62 hours improve by less than twelve minutes each. The phase and amplitude are still inconsistent with a single well-mixed storage volume in September and the storm. Neither an offset to the clock nor an extra storage coefficient is justified.

At node 353 at least two channels each supply 10% or more of incoming channel water at 48 to 50% of the supported timestamps. Giving each time equal weight, channels 433 and 434 together account for about 92% of incoming shares. This is a mean of shares over reversing flow, not the fraction of the season's discharge. The mixed junction can disagree with the adjacent channel cell by 121 to 444 µS/cm RMS while channel 495 delivers water to it. Looking only at that node would miss the difference between channels. The signal persists when water comes back up channel 495. The projected point reduces RMS in both directions in each event, but cannot prove where the sensor was or which part of the channel it sampled.

In week two between 79% and 98% of the squared change from updating the initial salt at the reference point came from shifts in daily means. The two-week evidence supports separating the mean concentration problem from the tidal timing problem. There is no change to the model or reference comparison.

## Evidence and reproduction

This is a local December 27, 2026 study with Sturgeon 2.1.2, revision `511623e1969e0cfd3aa880995c5d1310c82f4379` and the documented local repairs. Use `python -B verify.py` here, with NumPy, the original bay_antioch_20261227 and related study files in their original directories. It checks prior and new controls, NPZ digests, map fractions, orientation and individual flow traces and recomputes `exact.json` and `junction.json`. The first file includes the earlier five-probe interpolation as a comparison. The second uses incoming flow as positive for each endpoint, then groups the mean of the previous three five-minute intervals by the sign at the reference channel. Zero is its own group. The incoming mixture is an estimate from endpoint cell means and contemporaneous flow. It excludes the details of substeps, external sources and storage. Its difference from the node is not a budget residual.

For full extraction use the two immutable packages, native build and setup in the [previous field report](../bay_antioch_20261227/README.md). Verify each 53-file manifest before and after. From an empty working directory on the isolated research guest run `python /path/to/emmaton.py /path/to/frozen-20261204 sep03` and repeat with `oct03` and `nov02`. Use `nov19-frozen nov19` for the storm. There are four JSON receipts and four NPZs. Their arrays store time, the free and initialized passive probes in the named column order, and the signed flow into each junction on a separate clock. Concentration is conductivity in µS/cm. Flow is in m³/s. Exact native sampling means the existing interpolation between model cell centres and junctions at the fixed projected distance. A cell sample instead takes the containing finite-volume cell.

An initial four-worker run stopped before scoring because a synthetic node used a tuple identifier. It lasted 287 seconds and peaked at 4,118,212,608 bytes. The extractor now checks membership in the declared junction set before converting identifiers. No model state, timing, geometry or test rule changed. Both runs preserved both 53-file packages. The corrected run took 367 seconds and peaked at 4,223,860,736 bytes. The original predictions, target clocks, 553-channel water hashes and inventory ledgers match. The largest unaccounted inventory fraction was below one part per million.

The three full events start at 08 UTC and have 336 hours on partly observed future boundaries. November 19 starts at 12 UTC with 332 hours and gaps. Day 14 has only 20 possible hours. Measurements may have been revised. At least 48 paired quarter hours are needed per day. Holding uses the original last reading within six hours of issue. The five sites are excluded from the update. These historical case studies do not show issued performance or a matched two-week comparison against DSM2. The region's RSAC092 reference and all existing station definitions remain unchanged.

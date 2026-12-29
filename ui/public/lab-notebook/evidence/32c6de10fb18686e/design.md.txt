# Existing field survey evidence and comparison rules

These 2,066 public USGS channel measurements appeared in the earlier [channel survey study](../bay_channel_surveys_20261229/README.md). All 2017–24 dates have already been seen. The identities, quality checks and score sensitivities were run first. The predictive comparisons below are frozen before calculation but remain development only. They cannot turn these years into new independent validation.

## Origin and target

Fit only observations through 2020 for 2021 and 2022 development, then only through 2022 for the 2023 and 2024 diagnostic refit. Reserve complete field measurements when a number identifies multiple channels. Primary comparison targets are positive, measured, single-channel field measurements at the measured discharge. A new field visit ID must not overlap training. Report all lost support. The comparison does not supply a chronological discharge forecast. Missing area and reverse flows have their own inventory.

Use equal station weight for mean squared natural log error before taking the square root. Use the median of station medians for absolute percentage error. Combine the first two score years, then average area, depth and width log error to rank methods. Keep the best non-production alternative even if it loses. Do not select again after opening the final two years. Compute paired station intervals with 4,000 draws, seed 261229. These comparisons cannot establish an independent gain.

## Methods

Keep the earlier production and selected alternatives. Test order changes, whole-measurement uniqueness, all training channel rows, visit weighting, likely survey bands, and two training-evidence gates for tidal storage. The single-law and visit-weighted controls use only positive complete single-channel inputs. In the storage models signed discharge is scaled by the training median magnitude. Include prior signed measurements for reverse-flow analysis. Tide components and annual season are evaluated from UTC time only. Activation needs prior single-channel reversals in three visits, 16 visits overall and at least eight positive complete samples. Outside the gate the production result must be unchanged.

In the band calculation, use the reported upstream or downstream offset, centered in 50-metre bins. Retain an unknown band. The probabilities combine nearby earlier log flows, optionally emphasizing similar season. Shrink band intercepts toward zero with four observation equivalents. Only an unavailable diagnostic may use the true later survey band. An explicitly hypothetical simultaneous composite adds signed component flows, positive section widths and areas, for an isolated sensitivity only. It cannot enter selection. A sum of widths need not represent the width of any single river.

## Paired sections

For the paired comparison retain all qualifying within-visit pairs. For the cross-visit sensitivity keep only pairs within a year. Match the shortest elapsed time first, then closest flow and stable identity, using each visit once. A change in measured area at similar flow could reflect location, stage, a changed bed or technique. These tests cannot identify the cause.

Hash the earlier diagnostic outputs, numerical sources and exact acquisition inputs before ranking. Hash both development comparisons and the chosen alternative before the final refit. Keep the synthetic cases, unrounded measurements and the unaltered agency source available for independent review.

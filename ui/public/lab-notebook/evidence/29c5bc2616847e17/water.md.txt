# What happened to the water and the salt?

A lower discharge error at Threemile Slough can come with more salt error at Bacon Island. A solution has to supply both the right volume and the right concentration, in the correct direction. Here **net** counts dates when total signed discharge error was no larger than in the reference. The integration uses the exact supported 15-minute readings on the USGS series. A gauge is a sample of the waterway. It may disagree with a section average.

## A check valve changed the answer far away

An opening meant to admit flow in only one direction at Discovery Bay occasionally accepted a reverse flow. That made the result depend on how a physically identical outlet at Liberty Island was written in the equation system. The local research version uses a simultaneous one-way and pressure condition. It eliminated both forbidden-flow endpoints and all 33 large residuals in 36,288 steps. The split and closed layouts then agreed across every start. The [solver build checks](solver-builds.json) show reproducibility. A small upward change in average conductivity error kept this experiment out of the default model.

## Threemile Slough

Measured at the same four locations in each run, the table shows the Threemile result. Discharge is the median of six root mean squared errors (RMSE) in m³/s. Reversal error is in minutes. Station change is the mean of relative conductivity RMSE changes over the supported station starts. The worst column includes all seven time windows. QUAL wins use the original seven nominal sites on three historical dates. Flow counts and the weights used for the averages differ. Each scenario identifier matches its machine-readable evidence.

| Experiment | Flow RMSE | Reversal | Net out of 6 | Station change | Worst case | QUAL wins / 21 | Beats hold / 231 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| loopzero | 220.30 | 5.52 | 6 | +0.0000% | +0.00% | 14 | 96 |
| loopstatic | 213.67 | 5.53 | 0 | -0.0631% | +1.10% | 14 | 96 |
| loopdynamic | 184.38 | 7.15 | 2 | -0.5301% | +5.15% | 17 | 97 |
| looptidaldrag | 183.82 | 7.44 | 0 | -0.6047% | +6.59% | 17 | 98 |
| loopinertial | 211.25 | 4.09 | 0 | +0.1855% | +9.53% | 15 | 96 |
| loopbothterms | 173.80 | 4.90 | 0 | -0.4504% | +7.24% | 17 | 98 |
| loopfullstep | 213.45 | 5.52 | 6 | +0.0292% | +5.41% | 14 | 96 |
| loopfulldrag | 182.92 | 6.78 | 6 | +0.2032% | +43.13% | 15 | 95 |
| loopfullboth | 172.56 | 4.57 | 6 | +0.3466% | +48.14% | 17 | 95 |
| looptwostep | 213.66 | 5.53 | 0 | -0.0566% | +0.96% | 14 | 96 |
| looptwoscale | 184.29 | 7.09 | 2 | -0.4735% | +3.60% | 16 | 97 |
| loopseparate | 212.99 | 4.80 | 6 | +0.7130% | +66.76% | 12 | 94 |
| loopmemoryhead | 217.11 | 5.24 | 1 | +0.0310% | +1.82% | 14 | 96 |
| loopmemorycarry | 195.83 | 4.07 | 0 | -0.0571% | +7.32% | 17 | 97 |
| loopmemorypath | 192.19 | 4.84 | 0 | +0.1400% | +14.73% | 15 | 97 |
| loopreturnfull | 217.06 | 5.27 | 1 | +0.0233% | +1.73% | 14 | 96 |
| loopreturnstatic | 217.12 | 5.26 | 1 | +0.0219% | +1.65% | 14 | 96 |
| loopreturndynamic | 194.09 | 5.11 | 1 | +0.0056% | +7.83% | 15 | 96 |
| loopfixedlinear | 210.72 | 5.58 | 2 | -0.0474% | +1.52% | 14 | 96 |
| loopfixedquadratic | 212.99 | 5.59 | 2 | -0.0315% | +1.02% | 14 | 96 |
| loopfixedinertia | 220.14 | 5.36 | 6 | +0.0298% | +1.09% | 14 | 96 |
| valveminimum | 220.30 | 5.52 | 3 | +0.0005% | +1.86% | 14 | 96 |
| lengthmass | 215.98 | 4.96 | 0 | +0.4381% | +15.44% | 14 | 95 |
| lengthdrag | 174.32 | 6.21 | 6 | +1.2153% | +101.40% | 12 | 92 |
| lengthboth | 169.00 | 4.19 | 6 | +1.5611% | +111.83% | 11 | 89 |
| lengthabove | 187.27 | 4.24 | 6 | +0.8780% | +63.44% | 12 | 92 |
| lengthbelow | 197.83 | 4.52 | 6 | +0.6583% | +43.83% | 13 | 91 |
| meshfull | 218.50 | 5.51 | 6 | -0.0042% | +1.85% | 14 | 96 |
| meshup | 219.11 | 5.54 | 0 | -0.1056% | +3.96% | 15 | 96 |
| meshdown | 219.70 | 5.49 | 6 | +0.0971% | +5.99% | 14 | 96 |
| meshmass | 214.20 | 4.96 | 0 | +0.4320% | +14.83% | 14 | 95 |
| meshdrag | 172.54 | 6.22 | 6 | +1.2260% | +102.81% | 12 | 92 |
| meshboth | 167.25 | 4.20 | 6 | +1.5665% | +113.20% | 11 | 89 |
| headboth | 220.29 | 5.53 | 0 | -0.0818% | +1.99% | 14 | 96 |
| headup | 220.54 | 5.55 | 0 | -0.1478% | +4.02% | 16 | 96 |
| headdown | 220.06 | 5.50 | 6 | +0.0680% | +9.28% | 14 | 96 |
| meanboth | 213.74 | 5.28 | 4 | +0.0237% | +4.47% | 14 | 96 |
| headfine | 218.56 | 5.52 | 0 | -0.0540% | +6.85% | 14 | 96 |
| meanfine | 217.23 | 5.44 | 3 | -0.0261% | +0.49% | 14 | 96 |

The loopzero row repeats the reference. Other loop runs adjust circulating discharge while preserving channel storage and junction balances. The length runs change acceleration or resistance inside the solver. The mesh runs allow existing middle sections to develop their own levels. The head and mean runs change how velocity or area enters the pressure balance. No variant passed all the water, salt, signed volume and competitor requirements.

## Liberty Island and Cache Slough

Early loss is the worst relative error increase across all stations in the first 48 hours. Local changes are medians over six dates at Liberty. Negative values are better. The 25-day slow store with seven days of prior history is labeled eve.

Scenario | Local wins / 6 | Local RMSE change | Second week | Early loss | Station change | Beats hold
---|---:|---:|---:|---:|---:|---:
easttest | 4 | -5.39% | -5.80% | +6.60% | -0.1476% | 96
northtest | 3 | -0.74% | +0.25% | +6.53% | -0.0311% | 96
bothtest | 4 | -4.96% | -5.23% | +13.11% | -0.1696% | 96
easttestslow | 5 | -5.97% | -6.46% | +6.43% | -0.1568% | 96
northtestslow | 3 | -1.19% | -0.43% | +6.37% | -0.0405% | 96
bothtestslow | 4 | -5.53% | -5.97% | +12.95% | -0.1788% | 96
eve | 5 | -6.07% | -6.46% | +5.45% | -0.1595% | 96
evefast | 4 | -5.63% | -5.95% | +6.14% | -0.1505% | 96
evesweep | 4 | -5.39% | -5.79% | +6.60% | -0.1476% | 96
evewash | 4 | -5.81% | -6.47% | +7.71% | -0.1515% | 96
dayfill | 5 | -5.97% | -6.46% | +6.43% | -0.1568% | 96
daydrain | 5 | -5.96% | -6.46% | +6.43% | -0.1566% | 96

The port conductance splits are hypotheses. No measured outlet widths were recovered here. The [geometry notes](reach_field.md), [control pairs](splitcheck-results.json) and [source hashes](receipts.json) describe the limits.

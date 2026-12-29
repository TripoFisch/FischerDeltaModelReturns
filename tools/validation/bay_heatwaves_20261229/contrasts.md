# Which changes survived the full thermal test?

Every candidate used the same 76,826 supported station-days. Negative percentages mean less paired daily root mean squared error (RMSE) than the previous smoothed air forecast. Each calendar has six comparisons, one per year and area. A pass requires the entire rule in the [study overview](README.md). The 362 additional summer starts are a subset of the full summer starts. The two short event columns show absolute RMSE in °C, lower is better, among all paired hours in each interior block.

Method | Summer change | Summer pass | Additional change | Additional pass | Spring change | Spring pass | Hot 2024 | Cold 2026
---|---:|---:|---:|---:|---:|---:|---:|---:
hold | — | — | — | — | — | — | 0.973 | 1.014
seasonal | — | — | — | — | — | — | 1.507 | 0.905
short | — | — | — | — | — | — | 1.339 | 0.958
smooth | — | — | — | — | — | — | 1.237 | 0.954
[fresh](fresh-scores.json) | -1.90% | 2/6 | -1.71% | 2/6 | -1.59% | 3/6 | 1.004 | 1.010
[after](after-scores.json) | -1.91% | 2/6 | -1.73% | 2/6 | -1.17% | 2/6 | 1.105 | 0.948
[age](age-scores.json) | -2.54% | 3/6 | -2.43% | 3/6 | -1.66% | 2/6 | 1.110 | 0.961
[difference](difference-scores.json) | -5.88% | 4/6 | -5.61% | 4/6 | -4.12% | 4/6 | 1.215 | 0.958
[innovate](innovate-scores.json) | -4.51% | 3/6 | -4.32% | 3/6 | -3.30% | 2/6 | 1.033 | 0.993
[advection](advection-scores.json) | -6.09% | 4/6 | -5.90% | 5/6 | -4.16% | 4/6 | 1.097 | 0.977
[overlap](overlap-scores.json) | -3.63% | 5/6 | -3.59% | 5/6 | -2.19% | 4/6 | 1.106 | 0.970
[pair](pair-scores.json) | -4.35% | 4/6 | -4.27% | 5/6 | -3.01% | 4/6 | 1.059 | 0.966
[consistent](consistent-scores.json) | -4.32% | 4/6 | -4.24% | 5/6 | -2.92% | 4/6 | 1.062 | 0.968
[water](water-scores.json) | -4.80% | 3/6 | -4.56% | 3/6 | -4.48% | 3/6 | 0.980 | 1.006
[steady](steady-scores.json) | -5.44% | 4/6 | -5.18% | 3/6 | -4.80% | 3/6 | 0.974 | 1.002
[transition](transition-scores.json) | -7.04% | 5/6 | -6.80% | 5/6 | -5.06% | 4/6 | 1.094 | 0.973
[trajectory](trajectory-scores.json) | -5.33% | 4/6 | -5.17% | 4/6 | -4.49% | 3/6 | 0.986 | 1.009
[bed](bed-scores.json) | -4.95% | 3/6 | -4.73% | 3/6 | -3.88% | 3/6 | 0.987 | 1.020
[still](still-scores.json) | -4.96% | 3/6 | -4.74% | 3/6 | -3.96% | 3/6 | 0.994 | 1.016
[shoal](shoal-scores.json) | -4.81% | 3/6 | -4.59% | 3/6 | -3.77% | 3/6 | 0.984 | 1.020
[peer](peer-scores.json) | -5.02% | 4/6 | -4.79% | 4/6 | -3.84% | 3/6 | 0.983 | 1.021
[island](island-scores.json) | -4.95% | 4/6 | -4.73% | 4/6 | -3.75% | 3/6 | 0.985 | 1.020
[exchange](exchange-scores.json) | -4.82% | 3/6 | -4.59% | 4/6 | -3.64% | 3/6 | 0.982 | 1.033
[biasmedian](biasmedian-scores.json) | +0.71% | 1/6 | +0.69% | 1/6 | +0.01% | 0/6 | 1.288 | 0.889
[contrastmedian](contrastmedian-scores.json) | -5.27% | 3/6 | -5.07% | 3/6 | -4.85% | 3/6 | 1.220 | 0.825
[biasmean](biasmean-scores.json) | +0.68% | 1/6 | +0.66% | 1/6 | -0.04% | 1/6 | 1.293 | 0.883
[contrastmean](contrastmean-scores.json) | -5.27% | 3/6 | -5.06% | 3/6 | -4.92% | 3/6 | 1.231 | 0.814
[biasshrink](biasshrink-scores.json) | +0.35% | 1/6 | +0.34% | 1/6 | +0.02% | 0/6 | 1.270 | 0.904
[contrastshrink](contrastshrink-scores.json) | -6.29% | 5/6 | -6.10% | 5/6 | -4.97% | 4/6 | 1.175 | 0.859
[mutual](mutual-scores.json) | -6.17% | 6/6 | -6.18% | 6/6 | -4.15% | 4/6 | 1.135 | 0.968
[middle](middle-scores.json) | -7.15% | 6/6 | -7.17% | 6/6 | -4.36% | 4/6 | 1.089 | 0.975
[strength](strength-scores.json) | -6.85% | 6/6 | -6.86% | 6/6 | -4.25% | 4/6 | 1.109 | 0.975
[autocorrelation](autocorrelation-scores.json) | -7.19% | 6/6 | -6.95% | 6/6 | -4.94% | 4/6 | 1.104 | 0.967
[trend](trend-scores.json) | -3.09% | 4/6 | -2.84% | 4/6 | -1.16% | 3/6 | 1.180 | 1.000
[accord](accord-scores.json) | -6.56% | 4/6 | -6.34% | 5/6 | -5.27% | 4/6 | 1.135 | 0.978
[departure](departure-scores.json) | -0.53% | 1/6 | -0.59% | 2/6 | -1.02% | 2/6 | 1.198 | 0.927
[unbalanced](unbalanced-scores.json) | -6.33% | 6/6 | -6.34% | 6/6 | -4.25% | 4/6 | 1.117 | 0.965
[persistent](persistent-scores.json) | -2.22% | 3/6 | -2.27% | 3/6 | -1.51% | 3/6 | 1.126 | 0.957
[community](community-scores.json) | -1.71% | 2/6 | -1.72% | 3/6 | -2.57% | 3/6 | 1.201 | 0.922
[combined](combined-scores.json) | -2.19% | 2/6 | -2.26% | 2/6 | -2.47% | 2/6 | 1.167 | 0.977
[agreement](agreement-scores.json) | -3.50% | 4/6 | -3.55% | 5/6 | -3.36% | 5/6 | 1.181 | 0.948
[forcing](forcing-scores.json) | -5.39% | 4/6 | -5.38% | 4/6 | -4.37% | 4/6 | 1.095 | 0.965
[equivalent](equivalent-scores.json) | -5.59% | 4/6 | -5.60% | 4/6 | -4.38% | 4/6 | 1.094 | 0.966
[sustained](sustained-scores.json) | -4.41% | 4/6 | -4.34% | 4/6 | -4.10% | 4/6 | 1.090 | 0.977
[run](run-scores.json) | -6.52% | 4/6 | -6.27% | 4/6 | -4.63% | 4/6 | 1.090 | 0.974
[slope](slope-scores.json) | -6.37% | 3/6 | -6.09% | 4/6 | -4.29% | 4/6 | 1.079 | 0.987
[reversal](reversal-scores.json) | -7.04% | 6/6 | -6.86% | 6/6 | -5.17% | 4/6 | 1.108 | 0.968

The individual files hold errors and failed checks for every panel and every station. The [four common controls](controls-scores.json) are stored once. Each station's error uses that station's own matched observations. The initial daily temperature, three-vintage median, residual correlation and mean drift estimates are addressed separately in [uncertainty](limits.md).

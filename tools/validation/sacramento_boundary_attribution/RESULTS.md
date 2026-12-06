# Structural attribution results

The unchanged five masks, all source volumes and all four old geometry cases are in [results.json](evidence/run1/results.json). All 40 original signed upper-boundary volumes match their frozen predecessors. The graph reproduces all measured cuts and internal Verona cancellation. Nothing is adjusted to zero.

## Can Verona alone explain both reaches?

For an integrated Verona change `dV`, upper residual changes by `-dV`, lower by `+dV`, and exterior by zero. Both reaches could therefore close only if their original residuals summed to zero. **None of the 20 retained window/storage cases meets that condition.** This is conditional on the old geometry and the other measured terms; it does not prove Verona is error-free or identify the actual missing process.

The following table uses the unchanged old median storage case. Means are m3/s on the original masks.

| Window | Hours | Upper | Lower | Exterior, invariant under Verona change | Lower if Verona were changed enough to close upper |
|---|---:|---:|---:|---:|---:|
| April pre-origin | 68.25 | -12.379 | +3.738 | -8.641 | -8.641 |
| April release | 186 | +0.866 | -13.808 | -12.942 | -12.942 |
| April later storm | 123 | -44.404 | -24.637 | -69.041 | -69.041 |
| November full | 303 | -53.930 | +4.811 | -49.119 | -49.119 |
| November transfer | 246 | -57.568 | +11.328 | -46.240 | -46.240 |

In November transfer, the upper and lower closure requirements for Verona disagree by **40.950 million m3**. Under any Verona-only change, at least one adjacent mean residual must retain magnitude **23.120 m3/s or greater** because their sum stays -46.240 m3/s. This algebraic lower bound is not a recommended calibration. All 18 cases in which the upper-closing requirement worsens the lower absolute residual are retained, including the April-storm harms; the two non-worsening cases are also retained.

## Which single boundary would have to change, and by how much?

These are **requirements, not measured errors or uncertainty limits**. Each row assigns the entire November median-storage upper deficit to one source while holding all other terms fixed. None is applied or selected. Unmeasured lateral storage and flows remain outside these quantities.

| Source | Original source mean, m3/s | Required source change, m3/s | Change / original absolute-volume exposure | Implied source mean, m3/s |
|---|---:|---:|---:|---:|
| Wilkins | 186.908 | +57.568 | +30.8% | 244.476 |
| FSB, lower Feather | 54.970 | +57.568 | +104.7% | 112.537 |
| Bear at Wheatland | 2.106 | +57.568 | +2,734.1% | 59.673 |
| Colusa Drain | 18.855 | +57.568 | +305.3% | 76.423 |
| Ridge Cut | 2.249 | -57.568 | -2,523.0% | -55.319 |
| Big Notch | 0.000 | -57.568 | Undefined | -57.568 |
| Butte Slough | 18.146 | +57.568 | +317.3% | 75.714 |
| Verona | 348.279 | -57.568 | -16.5% | 290.712 |

Signed RCS reversals are preserved. Its denominator integrates absolute flow, not the smaller net volume. The RCS-only requirement would reverse its whole-window mean; this does not establish that such an error is physically possible or impossible. Big Notch's reported zero has no meaningful multiplicative error scale, and the required negative outflow must not be called a measured return. The provider already warns of low-flow uncertainty. No retrieved source supplies a calibrated error bound for these entire masks.

An unmeasured exterior inflow of 50.982 million m3, or an additional storage change of -50.982 million m3, is algebraically the amount needed for the November upper gap if that were the only missing term. These are residual-equivalent quantities, **not observed flows, inferred geometry, or estimated storage**. Missing withdrawals have the opposite sign. Transfers wholly inside the expanded volume cancel.

## Source outcome and limits

New primary RCS metadata resolves the previous availability question: contemporary raw flow/velocity products are advertised through December 2. Their values were not obtained by the bounded form replay, so no WDL-versus-CDEC comparison or QA improvement is claimed. The original responses and failed replays are preserved; HTTP success is not data support.

The new operational documents improve topology and monitoring provenance. The Sites attachment is a draft; the DWR plan gives operating targets and planned contractor sites. Neither supplies current KLG sensor mapping, dated KLG/KNL head references or an independently checked 2026 discharge. NIC stage, retired BPG flow, the BRW mirror and proposed diversion capacities cannot fill the boundary gap.

No new independent event was eligible. Old storage remains a gauge-section sensitivity, not connected-storage hypsometry. The numerical process used 0.0020 CPU seconds and 20,712 KiB maximum RSS; cgroup counters have a different accounting scope. Ten tests and 2,589 independent read-only checks pass. Actual closure and prediction improvement: **none**.

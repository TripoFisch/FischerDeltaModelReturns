# Sacramento follow-up results

**Actual improvement: better evidence about gate operations, source identity and unsupported boundary alternatives. No demonstrated water-budget or forecast improvement.** The original median-storage November-transfer deficit remains 50.982 million m³. No parameter, flow, storage coefficient or source clock was corrected.

Every number below is a signed residual in m³/s on the identical original mask, with the old median-width storage. Linear is the unchanged reference. Left and right are fixed native-span holds, not selected models.

| Window | Hours | Upper: linear / left / right | Lower: linear / left / right | Whole: linear / left / right |
|---|---:|---|---|---|
| April pre-origin | 68.25 | -12.379 / -12.404 / -12.354 | +3.738 / +3.603 / +3.874 | -8.641 / -8.802 / -8.480 |
| April release | 186 | +0.866 / +0.904 / +0.827 | -13.808 / -13.682 / -13.934 | -12.942 / -12.778 / -13.107 |
| April later storm | 123 | -44.404 / -44.336 / -44.472 | -24.637 / -24.747 / -24.528 | -69.041 / -69.082 / -69.000 |
| November full | 303 | -53.930 / -53.903 / -53.957 | +4.811 / +4.762 / +4.860 | -49.119 / -49.141 / -49.097 |
| November transfer | 246 | -57.568 / -57.546 / -57.589 | +11.328 / +11.255 / +11.402 | -46.240 / -46.292 / -46.187 |

The largest upper change from the native representation alone is 0.068 m³/s. The left hold slightly improves November upper and lower absolute residuals while worsening the whole-reach residual; the right hold does the reverse. All cases stay visible. The complete result includes zero/p10/median/p90 storage, individual-source changes and 60 worsening comparisons. The old storage approximation still worsens the lower reach in every window and both reaches during the April storm; this experiment does not repair its geometry.

The fixed non-mainstem clock audit admits 77 of 125 full-mask cases, including all 25 zero shifts. Unsupported cases remain unavailable, not scores on a favorable intersection. The largest supported one-source change is about 1.060 m³/s for April-release FSB. In November transfer, CDR ranges from -0.0541 to +0.0541 m³/s and BSL from -0.0635 to +0.0636; FWB remains zero. Nonzero FSB and RCS shifts do not cover the complete original mask.

The new gate responses contain 47,060 raw readings, of which 36,015 pass the fixed percent/blank-flag rule. There are real operations changes, but no fully supported ten-channel interval. One valid gate-1 reading at April 6 07:30 source time is isolated; it cannot bridge the remaining missing channel. On November-transfer endpoints, six channels consistently report positive openings and two consistently report zero. This establishes neither an all-gates-closed explanation nor a discharge hydrograph. Out-of-range values remain raw, including 101%, which is not rounded to fully open.

The official historical KLG flow series is gate/head-derived and ends before 2026; the Sacramento Slough series is also discontinued. KLG's current vertical reference and exact slide/flap channel mapping remain unresolved. Natomas' current compliance page is byte-identical to the prior retrieval and links the same incomplete November 25 PDFs; no new tail, clock semantics or return flow was established. Direct outlet, current storage and independent-event gates therefore fail without changing the budget.

Nine focused tests pass locally and on compute; 684 independent scalar checks pass. All 40 original upper signed volumes reproduce exactly. See [full results](evidence/run1/results.json), [gate endpoint inventory](evidence/gate-endpoint-audit.json), [source audit](source-audit.json) and [execution receipt](evidence/execution.json). No production implementation defect was established and no production change was made.

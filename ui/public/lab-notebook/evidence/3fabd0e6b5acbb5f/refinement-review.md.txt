# Independent review of the retained c/f/g refinements

The isolated 125 m / 30 s / Courant 0.7 response is absent in the smaller exchange-step controls and the smaller Courant controls. Large spatial sensitivity of dye transport remains. This is evidence about synthetic numerical behavior, not observed skill or a converged real Bay/coast prediction. All comparisons retain the original anomaly and the original density-case failure.

## Integrity and completion

The read-only checker independently reconstructed budgets, exact common timestamps, and summaries from raw inventories and accepted transfers. It did not import the producer or run the native solver. The separate frozen plan identities are retained in `analysis.json`:

| Matrix | Plan SHA256 | Completed / declared | Audit checks |
| --- | --- | ---: | ---: |
| b | db36904efa8b3c427d9da255031d78463756b67620a24868d8b20923de955120 | 30 / 31 | 1,499,296 |
| c | a74aa52169e6ffd98bc414ff5cc719487f3c0ae7400411eb6f07b37eaf3d73de | 6 / 6 | 608,239 |
| f | ae2b2d2c699e4d0d3c3b9916b19a6ad75e36cd13f07be73cb39cdd4abfce221c | 3 / 3 | 882,418 |
| g | 46d41db7bc8eb2370d56c6ca2757f4732354000012982696a8f93bc3b31dc9f1 | 2 / 2 | 330,919 |

All 3,320,872 arithmetic checks passed. This does not convert b's `density_exchange-l2-dt60` into a completed case: its retained witness stops at 4,380 of 44,712 s with matching reported rollback hashes. All four matrices here use the original strict coupler and the same corrected native solver; later guess-retraction runs are separate experiments.

Across the five additional f/g controls, the maximum step residuals were 1.60828e-6 m3 globally, 5.13014e-5 PSU m3 globally, and 6.57272e-14 kg dye globally. Gate-only maxima were 4.42051e-8 m3, 1.21980e-6 PSU m3, and 6.19468e-14 kg. These are far below the unchanged inventory tolerance, `1e-7 + 1e-10 * max(before, after, gross throughput)`. Budget closure does not establish a correct trajectory.

## Timestep and Courant controls

Every row below uses four layers, 125 m cells, the same physical release, and the full 89,424 s horizon. Values are final raw dye inventories in kg, not unique exported parcel masses.

| Matrix | Exchange step (s) | Courant limit | Bay | Gate | Coast | Maximum speed (m/s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| c | 60 | 0.7 | 0.928579 | 97.141389 | 1.879278 | 0.119037 |
| c, retained anomaly | 30 | 0.7 | 4.406745 | 88.148650 | 7.191439 | 0.316030 |
| f | 15 | 0.7 | 0.930446 | 97.140086 | 1.878555 | 0.119105 |
| f | 7.5 | 0.7 | 0.930677 | 97.139670 | 1.878703 | 0.119104 |
| g | 30 | 0.35 | 0.931694 | 97.136003 | 1.881337 | 0.119076 |
| g | 15 | 0.35 | 0.932050 | 97.135772 | 1.881158 | 0.119100 |

At Courant 0.7, 15 versus 7.5 s has owner-dye RMS difference 0.000129713 kg, maximum difference 0.000702357 kg, basin-level RMS difference 0.0000256620 m, and coast-section-flow RMS difference 1.45680 m3/s on 5,963 exact common times. At Courant 0.35, 30 versus 15 s gives respectively 0.000231671 kg, 0.00152959 kg, 0.000101808 m, and 5.44858 m3/s on 2,982 common times. At fixed 15 s, Courant 0.7 versus 0.35 changes owner dye by RMS 0.00139356 kg and maximum 0.00431386 kg.

The retained 30 s / Courant 0.7 case differs strongly in the carrier flow as well as dye: reducing Courant at fixed 30 s changes coast-section flow by RMS 1,404.44 m3/s and final Gate dye by +8.98735 kg. The 60 s case also lies near the fine-control endpoints, so the original sequence is nonmonotone. These controls localize a timestep/Courant sensitivity; they do not uniquely identify its cause or prove unconditional stability. No member was removed to manufacture a convergence ratio.

At 250 m, the 60/30/15 s owner-dye RMS differences decrease from 0.00242767 to 0.000662562 kg, ratio 3.66407, on 1,492 common times. Level and flow difference ratios are 3.93933 and 3.77426. These are empirical differences between solutions, not errors against truth or a demonstrated formal order.

## Spatial and layer limitations

At fixed 15 s and Courant 0.7, the substantial grid sensitivity persists:

| Cell length (m) | Bay dye (kg) | Gate dye (kg) | Coast dye (kg) |
| ---: | ---: | ---: | ---: |
| 500 | 12.087697 | 73.152587 | 13.820816 |
| 250 | 4.617662 | 88.604882 | 6.475432 |
| 125 | 0.930446 | 97.140086 | 1.878555 |

On 5,963 exact common times, successive owner-dye RMS differences are 6.01544 and 2.88380 kg, ratio 2.08594. Coast-flow RMS differences are 22.3746 and 12.6328 m3/s. Reduced artificial spreading under spatial refinement is a plausible interpretation of the greater retained Gate dye, but these data alone do not isolate numerical dispersion from other discretization effects. Export magnitude remains unresolved.

The original b report retains all layer and depth-release outcomes: final top-release coast dye is nonmonotone over 1/2/4/8 layers; bottom-minus-top coast inventory at four layers is +1.12992 kg. That difference also includes the declared top-layer external withdrawal, so it is not a pure depth-response estimate. No actual lateral mesh, settling, surface particle physics, or observational validation is present.

Counterflow means opposite nontrivial layer flows on the same face at the same sampled instant. On the 1,492 times shared by the four Courant 0.7 / 125 m runs, any-face counts are 97, 313, 95, 95; coast-face counts are 72, 14, 74, 74. Counts over each run's own timestamps are not directly comparable. These are snapshots, not event durations, independent events, or lateral circulation evidence.

## Native defect checks and reproduction

The separate manufactured legacy-API controls retain the old salt creation defects: +25 PSU m3 for a full-drain case and +40 PSU m3 for four-face fan-out. The candidate gives zero residual for both, with zero water residual for old and candidate. These small controls establish a concrete conservation repair; they do not validate the spatial transport prediction. The retained verification receipts record 15 optimized native Rust tests, 11 Python native/plugin tests (including seven independent donor-budget/binding checks), and strict native lint checks. The witness auditor originally had 19 adversarial tests; its later optional retraction-counter extension has 20 and is separately identified.

Portable, read-only reproduction (use a new output directory):

```text
python analyze_controls.py --matrix b=PATH_TO_B_RESULTS --matrix c=PATH_TO_C_RESULTS --matrix f=PATH_TO_F_RESULTS --matrix g=PATH_TO_G_RESULTS --audit PATH_TO_ORIGINAL_AUDIT --out NEW_OUTPUT_DIRECTORY
```

Use the exact original audit SHA256 `b4f7840437eb9696f067f37e36e5126aaa44e1d4b5686ffaf39fd5cde50a3147`, preserved as `../audit-original-b4f7840437eb9696.py`, to reproduce the frozen audit identities. The analysis accepts all four explicit paths and refuses silent omission. `analysis.json` retains all input hashes, common-time hashes, individual metrics, and separate plans. The older b and c reports and receipts remain unchanged.

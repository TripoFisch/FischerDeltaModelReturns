# Testing channel sections and storage below the Bear junction

27 December 2026, two follow-up experiments. Use the same Sturgeon 2.1.2 base, three gauge archives, seven days of history and original 72-hour mean discharges as [the Feather storage tests](../bay_feather_storage_20261227/README.md).

- **Area derivative.** Change the first and second reservoir times to the derivative of stored volume with respect to discharge from the prior section fits. In a reach of length L with A = aQᵇ, this is LbA/Q. The short Sacramento segment remains unchanged. Relative to the original, total FSB travel times were 42–45%, and Bear times 60–90%. The old upstream Gridley geometry is a proxy. This test cannot establish the local response from one historical shape.
- **Storage below the junction.** Keep the original times, carry each first reach unchanged and then apply two reservoirs below the confluence. Use only known samples, with exact quarter-hour adjacency required for interpolation. After the last known flow reaches the join, keep that input steady.

All entries use the same measured clock. Values are RMS / mean absolute discharge error in m³/s through the initial Wilkins to Verona transit.

| Archive | Pairs | Original three stages | Area derivative | Storage below junction |
| --- | ---: | ---: | ---: | ---: |
| April | 641 | 13.22 / 8.42 | 17.23 / 10.66 | 11.88 / 7.96 |
| May through October | 8,819 | 4.93 / 3.45 | 5.25 / 3.59 | 5.06 / 3.49 |
| November through December 3 | 931 | 10.32 / 7.19 | 10.29 / 7.19 | 10.36 / 7.24 |

The section change hurt early April and the warmer period. Waiting to spread the pulse helped April overall, while hours 1–6 worsened 5.62% against the three-stage method. The November and warm scores worsened. Neither alternative passes. Shortening the time a calculation needs to settle made more starts usable, but the comparison excludes any new starts lacking a matched control. April, warm and November available starts were 48, 574, 59 for the earlier model, 52, 643, 85 with the new times and 50, 619, 75 when spreading begins later. No negative discharges occurred. Worst interval imbalance was below 2.1 × 10⁻⁹ m³ in the modeled storage. A pure fractional translation is sampled before storage. The balance does not measure the sampling error of that translation.

## Reproduction

With NumPy, SciPy and the model Python environment run `PYTHONPATH=python python -B tools/validation/bay_feather_shapes_20261227/verify.py` from the model root. To repeat the simulations run `variations.py april 0 1`, `variations.py november 0 1` and `variations.py warm I 4` for I from 0 through 3 in an empty research directory. Preserve all earlier studies. The six receipts identify their exact source array, with two alternative forecast columns in table order. They include the ratio of new to previous response times and maximum interval residual at every successful issue. The guest ran six single-thread jobs in 29 seconds using peak 239,702,016 bytes. Verification ran on both machines. The guest verification and 82 tests took nine seconds with peak 126,095,360 bytes. No model setting or existing result changed.

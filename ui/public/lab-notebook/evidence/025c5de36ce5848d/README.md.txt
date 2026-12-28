# What happens to the pulse below the Feather?

27 December 2026 UTC. Three registered experiments on Sturgeon 2.1.2 at `511623e1969e0cfd3aa880995c5d1310c82f4379` plus prior watershed repairs. Keep the original [Verona comparison](../bay_confluence_20261227/README.md) intact. These are overlapping measurement-time replays. The original delivery times and all water exchanges are unknown.

## Timing and storage

Propagating every change from FSB and Bear unchanged had made Verona worse in the warmer months. The first alternative allows each reach to store water. The characteristic times remain the existing estimates for the upstream branch, lower Feather below their confluence and Sacramento below the Feather. The second alternative spreads the entire response with one linear reservoir per tributary, keeping the sum of the times. Both add only changes relative to the routed value at issue. Wilkins is the common translated upstream signal. Neither alternative alters a reported measurement.

The following RMS / mean absolute errors in m³/s use matching observations through the first Wilkins transit.

| Archive | Starts and pairs | Hold Verona | Wilkins only | Translate both streams | Three stages | One stage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| April | 48 / 641 | 39.87 / 25.95 | 32.79 / 18.99 | 14.80 / 9.27 | 13.22 / 8.42 | 16.26 / 9.91 |
| May–October | 574 / 8,819 | 5.63 / 3.72 | 5.30 / 3.70 | 6.24 / 3.89 | 4.93 / 3.45 | 4.89 / 3.44 |
| November–Dec 3 | 58 / 931 | 18.20 / 12.54 | 10.99 / 7.63 | 10.34 / 7.13 | 10.32 / 7.19 | 10.37 / 7.21 |

Three stages helped most in April. In November RMS barely improved and absolute error rose against translation. Even in April some lead groups lost as much as 47% against translation. One stage was slightly better in the warmer period and worse in the other two. Neither candidate passed all preregistered tests. Keep both in research.

There were 72, 708 and 102 possible starts, respectively. The additional requirement of uninterrupted 15-minute inputs for five total storage times after a restart leaves 48, 574 and 59 starts with any comparison. Only 16, 520 and 27 have both the full 336-hour span and common readings. This selection explains why the matched controls differ from the broader earlier experiment. No predicted discharges were negative. See `matched.json` for available pairs, signs, lead groups, residuals and longer-term errors.

## Does splitting the water double-count it?

Each tributary contributes its own change through two common downstream stages. With the same linear coefficients, summing these responses reproduced the independently integrated four-state junction. Using 300 and 900 seconds and both equal and unequal time constants, maximum disagreement was below 5 × 10⁻¹³ m³/s. A net 13,500 m³ input closed to better than 10⁻⁸ m³ including partial storage. The deliberate gap forced a restart and the forecast ignored later readings. Peak historical interval imbalance was 3.44 × 10⁻⁹ m³ or less. Actual channel volumes, storage locations and missing withdrawals remain unverified.

## Reproduction

With Python, NumPy, SciPy and the original model environment run `PYTHONPATH=python python -B tools/validation/bay_feather_storage_20261227/verify.py` in the model root. To regenerate the arrays run `routing.py april 0 1`, `routing.py november 0 1` and `routing.py warm I 4` once for each I from 0 to 3 in a clean research folder. Keep the earlier confluence and causal storage studies in place. Each file contains all attempted issue times. Its rows hold the issue, lead hour, transit hours, observed discharge and five forecasts in table order. Checks include maximum interval residual and three times per path. Controls were rechecked before scoring.

The six single-thread jobs ran in one bounded guest unit for 32 seconds and peaked at 227,102,720 bytes. Both machines reproduced the saved comparisons and independent integration. The guest verification and 82 regressions took 11 seconds with peak 146,296,832 bytes.

# Can partially active withdrawals explain a smoother dry-season salt response?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-demand-motion-20261229.html) · Suisun Marsh · 2026-12-29 · completed

Partially active withdrawals helped salt predictions at the head of Tom Paine Slough. Neither overlapping pump settings nor a pressure-sensitive intake resolved the final-day loss, and the ordering challenge still matters.

## Question

Do the Tom Paine gains persist under pump memory, head-dependent supply, or equivalent hydraulic calculations?

## Method

Test two prior-state intake laws in the original 2.0–2.2 ft interval. Independently compare the existing continuous law under a channel reorder and a stable inlet equation.

## Measured

Withdrawal histories, intake pressures and stage, conductivity, water and salt ledgers, hold and matched-model skill, and numerical equivalence.

## Results

The two alternatives reduced mean conductivity error at Tom Paine from 472.18 to 338.76 and 339.54 µS/cm. Each improved the three affected measured starts and left two unchanged. November 19 lacked Tom Paine readings in its original archive.

The original August 19 water-level error of 1.384 ft rose to 1.412 ft under overlapping relays and 1.471 ft under the intake law. The October 3 error fell from 2.480 ft to 2.444 and 2.427 ft. The pressure-limited law can still switch very frequently. The relay has memory through the overlap.

On August 19, exchanging the carrier branches on reach 477 changed the common fractional command by up to 0.0000135 m³/s, an absolute volume gap of 3.98 m³. Neither endpoint switch changed. Peak remote conductivity changed by 6.16 µS/cm. Under the separate minimum-law inlet, the command gap was at most 1.05 × 10⁻¹³ m³/s. No difference survived packing the effective demands. Peak conductivity still moved by 0.000116 µS/cm, missing the 0.00001 equivalence test. The larger ordering challenge and local-head extension therefore stopped.

In 233 regional comparisons the mean fell from 433.93 to 431.07 and 431.09 µS/cm. Wins over holding stayed 96 of 231. Both alternatives won 14 of 21 against DSM2 QUAL and gave 853.08 µS/cm against 859.41 on the matched full window. The relay missed the strict five-day no-loss test by 0.00073 µS/cm. These are conditional comparisons elsewhere in the network.

Both arms passed the broad flow check. At Tom Paine on the last day of September 3 the errors increased by 11.05% and 11.49%. Neither qualified.

## Physics

Activation governed by a distribution of thresholds is mechanically possible. The local stage offsets and unknown pump operations prevent inferring their distribution from conductivity. The minimum-law challenge largely isolates a separate numerical effect.

## Prediction

The local mean improvement in development data was substantial. One lead band failed in both alternatives and neither increased the number of matched competitor wins.

## Decision

Keep the original controls. Separate mean source concentration and water-level errors from pump response before attempting another controller.

## Limitations

Dry-period measurements motivated the test. None of the four commands has a measured operation series. A successful alternative response cannot alone establish real operation.

## Reproduction

Use the existing demand-switch studies and the private minimum-law branch. Run tp_motion.py screen and then tp_motion.py CASE ARM for the two active pilots, September 3 and November 19 with drelay and dsuction. Run dcommonswap, drefminimum, dcommonminimum and dcommonminimumswap on August 19.

Run tp_motion.py benchmark tp-motion drelay dsuction. Run tp_motion_review.py paired tp-motion-dcommon aug19 dcommon dcommonminimum and the individual command reviews with their recorded case and arm lists. Run tp_response.py tp-alternative aug19,oct03 dref dcommon drelay dsuction and tp_tail.py tp-motion drelay dsuction.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Before inspecting the challenge-period comparisons, retain the linear observation rule and sample the documented instrument projection, both ±10 and ±50 m, the stage projection, junction and first cell. Compare each at its unchanged location under each controller. Reuse the original scaling, single-reading and hourly checks. Count each relay’s transitions separately because two independent withdrawals may never both be off at the same instant. Keep exact numerical equality separate from negligible continuous-command discrepancies.
- 2026-12-29 · Finished two additional physical hypotheses, order challenges, signed commands and all regional checks. The new controllers were not adopted.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-demand-motion-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-demand-motion-20261229.json)

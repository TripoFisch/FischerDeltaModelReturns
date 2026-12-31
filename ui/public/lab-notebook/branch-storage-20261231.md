# Can channel storage explain the flow mismatch inside Steamboat Slough?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/branch-storage-20261231.html) · Forecast scoring · 2026-12-31 · completed

Accounting for the changing amount of water above the Steamboat meter reduced the linked flow error by 0.08 m³/s. It also made Sutter slightly worse. Weighting only by width did not help both sites.

## Question

Do monitoring positions, wetted width and a five-minute water balance give better local flow than a straight line between modeled endpoint rates?

## Method

For the six predeclared launches keep every previous length projection and gauge position. Compare an allocation by wetted width to a second method using storage tendency between the preceding and current five-minute model surfaces. Use only simulated water states. Keep mass discrepancy explicit and preserve both endpoint values. Lock all records before returning to the earlier gauge masks.

The first endpoint capture stopped because the archived transport grid lacks hydraulic sections. It produced no accepted predictions. Read the original source sections at the same channel IDs instead. Verify channel lengths and geometry hashes across all cases, then regenerate the incomplete capture in a separate directory.

Test synthetic rises, falls, reversals, zero discharge and signed compartment balance. Match the same original timing rules. The separate endpoint-clock audit supersedes the snapshot assumption in the plan. The original DSM2 rate is already step-weighted. The inherited column called weighted adds a second temporal smoothing.

## Measured

Flow root mean square error in m³/s, phase mismatch in minutes, amplitude, strong-current sign and date sensitivity. Report undistributed residual separately from algebraic closure. The original stages were kept exactly.

## Results

Exact endpoint identity held on every date. After explicit distribution of the residual, the largest independent algebraic compartment error was below 0.000000000001 m³/s. The original residual remained smaller than the storage tendency in every comparison.

In the six linked Steamboat histories the RMS storage rate was 6.22–7.42 m³/s. The undistributed RMS residual was 0.057–0.137 m³/s. At the operator coordinate, the integrated width fraction varied from 70.35% to 70.52%, near the 71.46% length fraction.

Using later Steamboat readings the linked errors at that position were 44.345, 44.345 and 44.261 m³/s for length, width and changing storage. Absolute twice-daily timing mismatch fell from 46.13 to 45.69 minutes under the storage alternative. The same storage method gave 41.743 for original Sturgeon and 41.797 for the matched DSM2 series. The earlier pair saw a 0.113 m³/s improvement for the linked case.

Later linked Sutter error increased from 28.988 to 28.998 m³/s under either change. Absolute timing mismatch rose from 53.04 to 53.09 minutes under the storage alternative. Neither method passed the joint geographic and directional tests.

## Physics

A pressure wave can store and release water unequally along a reach. These channels have too little unresolved variation in the reconstructed water surface to explain the remaining Steamboat mismatch. Algebraic closure does not verify a modeled water profile against the real channel.

## Prediction

Measured effects are small compared with the 44 m³/s error and the discrepancy with other models. The second reference smoothing can shift apparent timing without changing any hydraulic calculation.

## Decision

Reject both projection changes for operations. Test the true internal solution and whether better-resolved longitudinal geometry changes the timing of the response itself.

## Limitations

The inferred intermediate surface varies linearly along the channel. Profiles can miss local acceleration and recirculation. Station positions are uncertain near the bank. None of the historical dates is an independent forecast test.

Steamboat’s later records support two dates and Sutter’s support four. Some direction and timing tests use fewer records than flow error. Repeated projections share readings and should not be counted as independent votes.

## Reproduction

Follow reproduction.md for the exact private observer and station replay. Run store_capture.py, storage_flow.py, grade_storage.py and verify_storage.py in that order.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Reject both projection changes for operations. Test the true internal solution and whether better-resolved longitudinal geometry changes the timing of the response itself.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/branch-storage-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/branch-storage-20261231.json)

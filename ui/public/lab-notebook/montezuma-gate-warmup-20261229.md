# Did gate decisions before launch change the salt carried into the forecast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-gate-warmup-20261229.html) · Suisun Marsh · 2026-12-29 · completed

The gate schedule during warm-up explained only 4.7% of the extra November salt error at Roaring River. Replacing the entire schedule still explained less than one third.

## Question

Are warm-up gate positions more important than the 84 later differences for Roaring River?

## Method

Exchange the delivered radial commands across geometries during warm-up only, then separately over all times. Keep the same initialization and forcing.

## Measured

Pressure, delivered commands, start-state salt, signed outlet volume and seven-band regional checks.

## Results

The two simulated controllers differed at 144 five-minute steps before or at issue and 84 afterward. Exchanging just the earlier radial commands changed two later feedback decisions in one direction, at 5 and 10 minutes after issue. The other direction changed none. Repeating the initial audit recovered the original commands and conductivity exactly after checking feedback against the correct trajectory.

The launch adjustment preserved the local concentrations in reaches 470, 474 and 476 in both warm-only interventions. Each through-run matched the corresponding warm-only run in command history and full water and salt inventory through initialization. This separates response after issue from the starting state.

On 1,344 matched quarter hours the Roaring River error rose from 1,018.98 to 1,180.99 µS/cm with the experimental geometry. Applying only the earlier original commands left 1,173.94. Exchanging all commands left 1,139.07. The reverse exchanges transferred 6.3% and 22.7% of the additional squared error, against 4.7% and 27.3% removed.

On days 3–5 the warm-only exchange removed 0.8% and transferred 2.8%. All commands removed 31.6% and transferred 33.3%. Neither direction met 50% on either interval. Regional error remained 401.61 µS/cm after all commands were replaced, against 398.86 previously. Gross inflow rose from 30.51 to 30.97 million m³, still below 32.72 million m³ originally.

## Physics

The inherited state and responsive gate commands have measurable effects. Together the commands account for a minority of the excess squared error. Other consequences of changing storage and hydraulics remain unresolved.

## Prediction

These interventions exchanged commands between simulations. They cannot establish actual gate positions or forecast performance.

## Decision

Reject the explanation that warm-up command differences dominate the penalty. Neither exchange met the registered condition for an August test. Retain the original controller.

## Limitations

Exchanged outcomes are simulated and may depend on future feedback. This exercise cannot select operational settings or qualify a forecast.

## Reproduction

Recreate the November 2 gate-response histories first. The initial gate_warm_preflight.py gcprehold run stops at its post-issue identity assertion. Keep those files. Run gate_warm.py nov02 with gcpreback, gcpresend, gclong and gcfrom in that order. Run gate_warm.py nov02 joint. The command and inventory receipts include checksums and the two subsequent feedback differences.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · The first November replay stopped on an audit assertion. Its first two post-issue slots were closed while the untouched control was open. The warm-only registration requires a return to this run’s own natural control. Recheck against that control, retain the earlier feedback mismatch explicitly, and require exact command and conductivity agreement on a second run. Compare inventory keys with the same serialization on both sides.
- 2026-12-29 · Repeated the first intervention and matched both warm-only histories to the corresponding full exchanges. No August case met the activation condition.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-gate-warmup-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-gate-warmup-20261229.json)

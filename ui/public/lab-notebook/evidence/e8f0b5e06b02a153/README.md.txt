# Hydraulic output arrays before the first complete interval

The native interface emits node levels, channel end flows and element values **after each completed output interval**. With the point option it also emits the initial channel state. In a 29-step run with one output requested every 30 steps, the first three tables legitimately have zero rows. A simulation of a pool without a channel can legitimately have zero channel columns. Neither case means the water level or stored volume is zero.

## What broke

The [previous clock test](../native_element_time_20261230/clock_test.py) exercises the native binding. The wrapper must convert those lists into arrays. The [registered contract](empty.md) and [original result](before.json) show two separate problems.

- When the first sample is still in the future, the wrapper asked NumPy to infer channel count from an empty table. With a zero time dimension this width is indeterminate. This raised 25 errors in the main matrix.
- With no channels the point conversion stacked an empty list. This raised 12 more errors, including ordinary completed periods. An empty point series still has a time dimension for the initial observation.

The [candidate](candidate.py) packs both the ordinary and stepped outputs. It uses the network sizes only after native validation and integration. It preserves the work performed during a final incomplete interval. No synthetic row is inserted. If there are no channels the two empty point arrays retain the input data type. The separate guard against sparse recording of a flooded block remains in force.

For N completed records, A nodes, C channels and E element values, the arrays have shapes (N, A), (N, C, 2) and (N, E). Point areas have shape (N+1, C, 2) and point volumes (N+1, C). Cell water on the stepped path has an initial row. Flow through each face records the change during the step.

## What determines the element width?

The [native summary](../../../crates/fdmr-math/src/saint_venant/mod.rs) emits each element's public unknowns followed by stored volume. The [Python wrapper](../../../python/fdmr_plugins/tidal_network/__init__.py) passes ungated pools, links and flooded blocks to the [binding](../../../crates/fdmr-py/src/lib.rs). A pool has its surface level, one flow per opening and its volume. A link has one flow and its volume. A flooded block has one flow per breach and its volume. Its many internal cell variables are private. A single initial level can initialize all of them. Gate devices in other APIs can add unknowns and are outside this width formula.

| Isolated and combined controls | Actual columns with rows | Columns with zero rows |
| --- | ---: | ---: |
| One link, no channels | 2 | 2 |
| One pool, two openings | 4 | 4 |
| One block, five faces across two breaches | 3 | 3 |
| All three with one rectangular channel | 9 | 9 |

[Forty cross-checks](widths.json) compare these fixtures at 29 steps, spacing of 1, 12, 29 and 30 steps, and at zero steps. Each is run both with and without points. All 34 valid cases matched native records and six intentionally restricted cases kept their original error.

## What stayed the same?

[The main comparison](contract.py) exercises seven synthetic configurations at positive five-second intervals. It covers a node alone, a pool, a channel, mixed channels and pools, two links, and flooded blocks with and without a channel. The full, partial and no-output windows include an explicit zero-step control and the binding's existing zero-spacing behavior.

- Of 98 cases, 51 originally returned values, 37 failed unexpectedly, and 10 were intentionally restricted.
- [The candidate](after.json) returns the expected arrays for all 88 valid cases. The earlier 51 successful outputs match exactly, including shapes, data type and array bytes. All 10 restrictions still apply.
- Independent checks compare the forced stage, prescribed pool accumulation, channel points, end flows, element summaries and per-cell water and exchange. Invalid initial conditions and malformed point widths remain errors. Six separate empty point tests cover zero, one and five point records in both 32- and 64-bit floating point.

Cases overlap between the two matrices. This is a controlled interface test using constructed inputs only. They give no evidence of improved physical skill or of a timing error in an issued forecast. The candidate only changes how completed data are packed.

## Reproduce offline

Use an existing compatible native extension, the project Python environment listed in [the first receipt](before.json), and an empty private scratch directory outside the source tree. From the repository root run

```bash
D=tools/validation/hope216_empty_20261230
python -B "$D/verify216.py" "$SCRATCH"
```

The [verifier](verify216.py) accepts the exact baseline or proposed wrapper. In a later checkout pass a preserved copy of either file after the scratch directory argument. It checks the SHA-256 identities before constructing private modules. The candidate edits are reversed in memory when the proposed version is supplied. The verifier also pins the compiled extension and older clock record in [checks.json](checks.json). A different build can have another binary hash. Reproduce the source comparisons with the matching environment before comparing exact receipts. Scratch contains only the two standalone wrapper copies. There are no model runs with real-world data, no external calls and no changes to the installed package.

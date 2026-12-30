# Do ambient pool particles drift through mapped banks?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/pool-drift-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

A pool step could span an island or finish ashore. Checking every proposed segment prevented all dry endpoints from originally supported starts. Five Dutch positions stopped moving.

## Question

When a particle drifts near the bank of a mapped pool, can an endpoint near a water sample still be on land or across an island?

## Method

Use the mapped polygon edges and interior holes in a shared spatial index, transferred once to the network worker. Test a whole segment after the existing sample proximity check. Until the declared map arrives the ambient pool walk waits at its seed position.

Compare identical Gaussian kicks at 1.1 m²/s every minute for one hour in both walkers. Alternate the starting sample index within each pool. A control crossing touches an edge, including possible overlapping map boundaries. Exclude and count unsupported starting positions.

## Measured

The measure is repeated unsupported endpoints, accepted moves, boundary contacts and immobile starts. Neither walker changes mass, releases or model currents.

## Results

On the original map, 38,074 supported seeds produced 2,284,440 paired steps. Dry control endpoints totalled 170,601, including 3,568 walkers finishing dry. No guarded walker finished a step dry. The control crossed mapped edges 8,086 times with both ends supported. The guard retained 2,210,987 of 2,279,949 accepted moves.

Every region cleared the movement threshold in both samples, retaining at least 94.7% of the number of accepted moves. Five of 14,483 Rhine–Meuse walkers made no move under the guard. All other regions kept every originally active test walker mobile.

On the final marsh map the supported set increased to 39,974 seeds. The same paired comparison over 2,398,440 steps reduced dry endpoints from 179,674 to zero. Rhine–Meuse fell from 92,060 to zero and New York from 12,576 to zero. The regional table includes all nine results.

## Physics

The pool has no resolved circulation. An ambient random walk should stay within mapped banks. This does not determine how much water the pool exchanges.

## Prediction

A display reconstruction does not measure forecast skill.

## Decision

Keep the mapped segment guard locally. Preserve explicit gaps and record the five stationary Dutch positions as unresolved. No production change.

## Limitations

The sensor here is a map. Rejecting an edge can also reject movement across an internal tile boundary or overlapping polygon edge. Five Dutch seed locations remain unresolved. No claim for 5,952 originally unsupported starts, of which 4,052 were still unsupported on the final map. A random walk says nothing about actual circulation.

## Reproduction

Use the replay guide. Compile the paired Rust probe with the operational sample lookup and segment guard. Run once with the original map and once with the accepted marsh map.

## Record history

- 2026-12-30 · Registered before new position measurements.
- 2026-12-30 · Keep the mapped segment guard locally. Preserve explicit gaps and record the five stationary Dutch positions as unresolved. No production change.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/pool-drift-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/pool-drift-20261230.json)

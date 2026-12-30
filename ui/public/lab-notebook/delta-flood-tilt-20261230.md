# Could a tilted flood surface improve the New Hope shoreline?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-tilt-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Earlier shorelines suggested higher water in the east. Carrying that slope into April misplaced more water than keeping the surface level.

## Question

Do spatially varying levels learned from earlier wet fractions improve the next photograph on ground withheld from the fit?

## Method

Fit one east and north tilt from earlier partial shorelines on training cells only. Rebuild both volume and occupancy for each orientation, and predict retained tilt, gradual flattening, instant flattening and reversed tilt.

## Measured

Compare spatial and fractional errors with level storage, check the reversed control, independent earlier halves and all mass balances.

## Results

Partial shorelines inferred eastward slopes of 10.2 and 18.8 cm per kilometre before limiting their magnitudes for the 6 April projection. At fixed removal, retaining the bounded slopes raised average coverage errors on the two separate halves from 3.28 to 6.81 and from 3.67 to 6.78 percentage points.

On 22 April the corresponding errors rose from 4.16 to 5.87 and 6.12 to 7.65 points. Reversing the tilt did even worse. Gradually reducing the gradient or making the surface flat again also missed the criteria.

At fixed removal each alternative passed just four of twelve combined spatial, date and visibility tests. Those four came from the nearly dry 8 May view. No alternative passed across dates.

## Physics

Partially flooded cells locate the edge of a flood. This edge can follow roads or steep banks. A plane through the edge cells alone can confuse terrain shape with a gradient driving the flow.

## Prediction

Historical diagnostic using earlier Landsat images and modern terrain. No forecast, independent production benchmark or competitor was scored.

## Decision

Reject the partial-cell slope. Test whether one-sided bounds from whole fields change the inference.

## Limitations

The tilt is constant within each roughly 100 m cell. It redistributes the same final volume across orientations, without solving for momentum or travel time.

A slope capped at 10 cm per kilometre and a seven-day decay are sensitivities. No measured water surface gradient was available.

## Reproduction

Use the offline steps in tools/validation/delta_flood_storage_20261230/README.md. The replay requires the previously checked New Hope image and terrain caches. Six numerical reports were reproduced byte for byte.

## Record history

- 2026-12-30 · Registered after the full-cell fraction test and before estimating any tilt.
- 2026-12-30 · Completed the registered comparison and repeated the offline checks. All six result files reproduced. No operational configuration or issued forecast changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-flood-tilt-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-flood-tilt-20261230.json)

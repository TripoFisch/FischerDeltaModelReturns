# Must every channel report whenever a single current turns?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-clock-events-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

At least one current started, stopped or reversed in every quarter hour. Less than two percent of individual flow connections changed direction or switched on or off in an average quarter.

## Question

Must every channel report whenever a single current turns?

## Method

Compare network-wide timing, separate faces and groups of connections that share a junction.

## Measured

Compare the water passing each connection and the amount stored against the known five-minute calculations.

## Results

Changes affected 146,800 of 8,325,184 active connection intervals. A screen for changes involving over 0.01 cubic metres per second still flagged 3,995 of 4,016 quarters.

A clock for each connection separately caused an imbalance of up to 1,084 cubic metres per second. Keeping connections together at each junction brought peak imbalance below 0.002 cubic metres per second.

Local grouping used about 37% of the active flow values. Some channel or pool storage still differed by 17.5% inside the quarter.

## Physics

A current can turn around between two reports. An average can preserve net volume while losing a trip in each direction.

## Prediction

No field forecast is being scored.

## Decision

Reject independent clocks for individual connections. Test joint timing with a separate check on storage.

## Limitations

Connection counts omit links that never carried water in a case. Clock and index overhead are not counted.

The reference is the five-minute hydraulic calculation on three development starts. There is no independent forecast comparison.

## Reproduction

Run the standard library checks on saved evidence or repeat all three replays with the verified input histories.

## Record history

- 2026-12-30 · Registered before comparing water clocks.
- 2026-12-30 · Reject independent clocks for individual connections. Test joint timing with a separate check on storage.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-clock-events-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-clock-events-20261230.json)

# Could drainage temperatures explain the downstream errors?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-return-bounds-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Even a five-degree change to all returns moved the downstream water by about 0.05°C on average. Warming helped inland channels but hurt Rio Vista and Beldon Landing.

## Question

Without a thermometer at the return itself, how strongly can incorrect drainage temperature move the simulated channels?

## Method

Run 14 full heat replays on unchanged water. Cool or warm positive receiving drains by five degrees after issue, within 0 to 40°C. Hold the surface law and all other sources fixed.

At each measured time find the error of the closest temperature anywhere between the three predictions. This intentionally favors the drainage hypothesis.

## Measured

Match the original 50,345 readings at six thermometers and seven starts. Check heating and cooling signs and ledger closure. Average site RMS errors within each start, then average starts equally.

## Results

Average solver error was 0.81555°C unchanged, 0.83029°C cooled and 0.80592°C warmed. Warming helped on five starts. At Old River it reduced error from 0.94908 to 0.87381°C, but increased Rio Vista from 0.49345 to 0.52569°C and Beldon from 0.88350 to 0.90670°C.

Only 1,657 of 50,345 readings fell within the range, about 3.3 percent. Even choosing a different best value at every measured time gave 0.77579°C error. No tested response went in the opposite direction by more than 0.00001°C.

## Physics

Direct tests of incoming heat put an optimistic scale on what better drain thermometry could explain without changing flow or sky exchange.

## Prediction

A uniform temperature adjustment trades errors between regions. The most favorable comparison uses later readings and cannot be forecast.

## Decision

Do not warm all drains. Independent return temperatures would be useful at Old River, but also test transport and surface heat because the drainage range leaves most misses unexplained.

## Limitations

The temperature shifts test sensitivity without measurements at drain outlets. The range is neither a confidence interval nor a bound on all possible heat inputs. These histories use archived water and weather.

## Reproduction

Run review_returns.py in the evidence folder to check scores and controls without private measurements. README.md describes how to rerun the measurements with the original private archives.

## Record history

- 2026-12-30 · Registered the question and comparison rules before examining the new evidence.
- 2026-12-30 · Completed all 14 direct solver replays. Retained both favorable and adverse results without changing any defaults.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-heat-return-bounds-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-heat-return-bounds-20261230.json)

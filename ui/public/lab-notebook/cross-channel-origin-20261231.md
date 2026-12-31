# Why did the November 19 run start with closed gates?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/cross-channel-origin-20261231.html) · Forecast scoring · 2026-12-31 · completed

The November closure is already present in the stored gate input two hours before issue. The native reader returned the same explicit zero. Daylight saving time, missing-value handling and a five-minute timestamp convention cannot explain a gap of more than four days.

## Question

Did the raw Delta Cross Channel record request closure, did time handling or missing values change the setting, and could the launch have used a better confirmed input?

## Method

Verify the original input package, stored rule and gate file against the relocated private copy. Decode the irregular DSS record with the native tool and an independent clock calculation. Compare only the six approved windows and three days of their own warmup.

Check entry counts, units, missing values and duplicates. Apply the last setting at each five-minute sample starting at the first visible entry. Preserve any time without an independent start value.

Pair like-directed operations within each window against the Reclamation extract. Test California civil time, fixed Pacific standard time and shifting the sampled step by five minutes either way.

## Measured

Signed operation-time discrepancies in minutes, count of directly reconstructed five-minute settings, missing markers, duplicates and command file identity.

## Results

Seventeen distinct operation records were available within the permitted scans. No missing markers or duplicate timestamps appeared. From each first visible record the independent mapping agreed on all 21,090 checked time steps, including overlapping warmup support.

The six assessment windows contained 11 logged actions and 10 changes in the archived command. The October 5 closure was 287 minutes early under local time and 347 early under standard time. The October 9 opening instead came 203 or 143 minutes late.

The input requested zero at 10:00 UTC on November 19. The launch was 12:00 UTC. The operation log recorded closure at 18:05 UTC on November 23. Both clock interpretations agree on these November dates. A single-step adjustment still leaves at least 104 hours between the two events.

A second zero is stored at the December 1 monthly boundary. It is consistent with the writer carrying forward the active setting. The archive does not establish when an original source became available.

## Physics

An irregular setting holds its previous value until another record arrives. The command itself matters even when the river subsequently reverses at the downstream meter. A recurring monthly entry is not another independent gate action.

## Prediction

The stored zero explains the requested setting in the historical model. It does not prove that the physical gates had shut. The source chain must distinguish a genuine closure from a gate estimate inferred from weak recent flow.

## Decision

Keep the archived setting and original timestamps. Examine the pre-issue sampling and receipt history separately. Do not substitute the later operator log as an advance input.

## Limitations

Only the permitted input intervals were inspected. A stamp already in effect before a three-day lookback cannot be independently reconstructed until a visible entry appears. This affects the beginning of the August 19 and October 18 tests.

The packaging metadata do not identify the issue-time source or prove a placeholder. No later observation or actual gate action was used to change a forecast.

## Reproduction

Run schedule_origin.py and the consistency checks in reproduction.md. The package and materialized gate inputs must have identical digests.

## Record history

- 2026-12-31 · Registered the protocol before opening new results.
- 2026-12-31 · Keep the archived setting and original timestamps. Examine the pre-issue sampling and receipt history separately. Do not substitute the later operator log as an advance input.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/cross-channel-origin-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/cross-channel-origin-20261231.json)

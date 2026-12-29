# Is the marsh tide arriving too soon from the west?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/montezuma-western-path-20261229.html) · Suisun Marsh · 2026-12-29 · completed

The western-route timing error grows fastest between Hunter Cut and Beldon Landing. That station does report water level even though its expected conductivity series is empty.

## Question

How does the observed tide through Grizzly Bay and Hunter Cut compare with the eastern route through Collinsville?

## Method

Use the archived DSM2 instantaneous water levels and the same UTC pairing test as on the eastern route. Verify direct interpolation against previously archived traces.

## Measured

Compare measured and simulated 12.42-hour delay between stations relative to both ends. Count station support before estimating any phases.

## Results

The measured 12.42-hour tide took a median 25.7 minutes from Hunter Cut to Beldon Landing. The matched DSM2 calculation gave 9.2 minutes. The modeled lead was 15.2–19.1 minutes on all six starts.

From Beldon Landing to National Steel the median observed delay was 22.9 minutes and the simulated delay 13.3 minutes. The relative error was 4.8–14.3 minutes early. From National Steel back to the marsh side of the gates the timing difference was within two minutes each time.

Port Chicago to Hunter Cut was within three minutes on each start. The hourly replay confirmed the quarter-hour pattern. Grizzly Bay did not return the requested level records. Every direct DSM2 extraction passed the National Steel and Collinsville identity check.

CDEC BDL reported no sensor 100 conductivity values in either requested duration. Its station table identifies sensor 324 for modern specific conductance. A separate registered test checks this code.

## Physics

The tide arriving in the western slough is close in phase at Hunter Cut. The larger discrepancies grow along the marsh route. The pairwise delays measure wave timing and cannot be interpreted as water-particle travel times.

## Prediction

The western route uses historical DSM2 hydraulic records only. Earlier Sturgeon checks agree closely at Collinsville and National Steel, but a copied western-stage error cannot be assigned to Sturgeon without an independent run.

## Decision

Preserve the model clocks and test the intervening bends and marsh storage. Check the Beldon Landing conductivity code separately.

## Limitations

This is a separate check on the matched historical DSM2 hydraulics. It cannot independently verify every Sturgeon stage or prove a physical cause.

## Reproduction

After the six pressure-path runs, retrieve fetch_west.py sources and execute west_path.py against the archived tidefiles.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Matched all six western and eastern gauges where supported. Recorded missing GZL and BDL series and initiated the separate conductivity-code check.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/montezuma-western-path-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/montezuma-western-path-20261229.json)

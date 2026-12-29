# Which timestamps in the old model archive precede the archive cutoff?

Can archived trajectories extending into January support a December-only operator test without touching the later interval?

## Design

The original import stopped on the legacy manifest label. Ownership is covered by map.sha256. A second attempt matched the source and stopped on the calendar guard before processing any contacts. The time array spans 20 December 2026 to 10 January 2027. Select only the overlap between December 2026 and the closed metadata history interval from window.json before calculating a discharge, speed, budget or error. The forecast tail is excluded even though these are simulation outputs.

Combine both import corrections in the runnable reader. Keep both earlier scripts, the same three meshes, and all hydraulic and contact checks. Compare the implementation against the original frozen script with only two local substitutions. Require the full source digest and each member digest. Record the applied cutoff in UTC, retained rows, dropped rows, cadence and availability of the first 25 hourly samples.

## Evidence and decision

Do not relax the calendar guard, source match, legacy checks or available wet support. If fewer than 25 hours survive, keep the historical pulse unsupported.

## Calendar and protection

Offline Sturgeon 2.1.3 experiments on the designated local compute guest, one core and 3 GiB. Use only the already documented DWR map, archived 2021 mesh, earlier development files and controlled physical cases. No 2025, C97, protected dates, operational station data, agency requests, production state or model writes. All design changes stay inside this experiment.

## Limits

These are model fields stored in a December archive. A selected series may still be a historical reconstruction. The archive cutoff cannot establish an operational issue time.

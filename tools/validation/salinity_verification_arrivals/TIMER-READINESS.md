# Installed verification timer: read-only readiness check

At 08:50 UTC on December 6 the verification timer was enabled and active on **bay-model**, managed by systemd PID 1. It does not depend on the laptop, this chat or an open SSH session. The latest 08:05 run exited successfully. All five completed T04 through T08 capture manifests and all five frozen prediction/baseline/source hashes matched. There were no retained failure receipts or interrupted attempts at inspection time.

The service is pinned to merged main `0947a50229c36e3c7305c8599eb53cc81212a7bb`. Its source is root-owned and read-only (0444); only the captures directory is writable by the `fdmr` service user. The live unit has a one-CPU quota, 2 GiB memory limit, zero swap, one numerical thread and a three-minute timeout in `fdmr-research-hour.slice`. The environment file is referenced by the unit; its contents were not read or retained.

The finite system timer runs at five minutes past each hour through December 20 and at 00:05 through 07:05 UTC on December 21. The code refuses new network requests at or after December 21, 08:00 UTC. This allows delayed observations for the frozen forecast, which ends December 19, 08:00 UTC. The last scheduled request is 47 hours and five minutes after that end. The timer can remain enabled after its finite calendar expires without creating further scheduled runs.

Each successful request retains the full elapsed observation prefix, raw provider response, real receipt time, QA decisions, scores and hashes under a new hourly capture. Earlier captures are never rewritten. An already complete hour is idempotent and performs no provider request. Failed attempts retain diagnostics; an HTTP failure need not contain a complete raw response. Interrupted attempts remain distinguishable from completed captures. The next scheduled hour requests the cumulative elapsed prefix and may recover delayed observations, without fabricating the missing hourly vintage. There is no automatic same-hour retry in the installed service.

`Persistent=true` allows systemd to catch a missed activation after a server restart, using the actual later request time. It does not replay every missed hourly vintage. Continued capture depends on the remote server, disk and provider being available. At inspection the capture tree occupied 1,188,206 bytes and approximately 2.01 TB was available on its filesystem; these are observed values, not a future capacity guarantee. The service has no cleanup operation. Public notebook updates remain a separate reviewed publication step.

## Durable read-only checks

```sh
ssh bay-model 'systemctl status fdmr-salinity-verification.timer --no-pager'
ssh bay-model 'systemctl show fdmr-salinity-verification.service -p Result -p ExecMainStatus -p ExecMainExitTimestamp'
ssh bay-model 'journalctl -u fdmr-salinity-verification.service -n 20 --no-pager'
python tools/validation/salinity_verification_arrivals/inspect_timer.py --out /path/to/NEW-inspection.json
```

The captures are stored at `/srv/fdmr-compute/research/salinity-live-verification-20261206w-v2/captures`. Unit files are `/etc/systemd/system/fdmr-salinity-verification.{service,timer}`. Read-only status inspection does not fetch observations or invoke the service. Do not restart the service to manufacture a second capture for an already completed hour.

The exact status properties, unit text, bounded journal, source permissions, completed capture identities and frozen-file hashes are retained in `evidence/timer-readiness/inspection-0850.json`. The portable inspector's SHA is recorded in that receipt. This inspection neither changed the timer nor made a provider request.

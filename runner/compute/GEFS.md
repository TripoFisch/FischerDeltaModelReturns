# Standing GEFS collection, with production forcing disabled

The compute container collects NOAA GEFS precipitation and retains the raw
source evidence. The model runner imports only verified compact forecasts.
These services build an archive of what was actually available, so future
forecast comparisons can respect capture and receipt times. They do not run
the Bay model, publish a new forecast, or establish forecast skill.

The first reconstructed November experiment found that adding week-two GEFS
rain worsened Dry Creek flow estimates with the existing runoff model. Even
observed future rain produced large errors. The regional
`[weather_ensemble] enabled = false` setting therefore remains in place.
See [the experiment](../../tools/validation/gefs_weather/README.md) and
[the runoff diagnosis](../../tools/validation/storm_runoff/README.md).
Collection and import do not change this setting. Enabling model consumption
requires a separate measured improvement against observations and strong
baselines; obtaining complete data is only the first step.

## Hosts, code and resource reservation

Use the same pinned release under `/home/fdmr/gefs-code` on both machines.
Set `PYTHONPATH` to that release's `python` directory; otherwise an older
installed package could supply the module instead. Record the release SHA,
source-file hashes, catchment-file hash, environment and unit files in the
deployment receipt. Do not replace the live runner's `/home/fdmr/fdmr` tree.

| Location | Responsibility | Paths and limits |
|---|---|---|
| Bay compute container | Download, decode and archive complete ensembles | Existing GEFS environment `/srv/fdmr-compute/gefs/venv`; raw and compact archive `/srv/fdmr-compute/gefs/archive`; catchments `/srv/fdmr-compute/gefs/areas.json` |
| Compute research slot 1 | Standard research worker, or one explicitly coordinated research job | `fdmr-compute@1`; retain its 1 CPU and 8 GiB job ceiling |
| Compute slot 2 capacity | Reserved for the weather collector | `fdmr-gefs-collect.service`: 1 CPU, 1500 MiB memory high threshold, 2 GiB maximum, zero swap, 64 tasks; **stop and disable `fdmr-compute@2`** |
| Existing model runner, CT705 | Fetch the compact archive over SSH and validate it locally | Python `/home/fdmr/venv/bin/python`; cache `/srv/fdmr-data/store/gefs`; catchments `/home/fdmr/gefs-code/gefs-areas.json`; SSH alias `bay-compute`; 0.5 CPU, 256 MiB maximum, 32 tasks |

The compute container retains its shared-host ceiling of 8 CPUs and 32 GiB
RAM. Slots are concurrency reservations, not pinned processor cores. A
research service and the collector can run together within those limits;
the second standard research worker must not become a third job. Short
SSH export processes serialize an existing compact archive; they do not
download or run the model. Preserve the container limits and the existing
research-worker limits when commissioning or restarting this feed.

The collector needs network access to NOAA. It runs as `fdmr`, cannot gain
privileges, sees a read-only system and home directory, and can write only
under `/srv/fdmr-compute/gefs` plus its private temporary directory. The
import service has the same read-only code boundary and can write only its
GEFS cache plus private temporary files. The exporter reads the archive
over the existing authenticated SSH connection; no new listening service
is installed.

## Configuration

Each host uses its own `/etc/fdmr-gefs.conf`, owned by `root:fdmr`, mode
`0640`. The exporter reads this file as `fdmr`, so a root-only `0600` file
would prevent transfers. Keep it root-writable only: the export wrapper
sources it as shell code. Use plain assignments compatible with both a
systemd environment file and a POSIX shell, without shell substitutions or
`export` statements. The file contains paths, not credentials.

On the compute container:

```sh
PYTHONPATH=/home/fdmr/gefs-code/python
FDMR_GEFS_PYTHON=/srv/fdmr-compute/gefs/venv/bin/python
FDMR_GEFS_ARCHIVE=/srv/fdmr-compute/gefs/archive
FDMR_GEFS_AREAS=/srv/fdmr-compute/gefs/areas.json
```

On CT705:

```sh
PYTHONPATH=/home/fdmr/gefs-code/python
FDMR_GEFS_PYTHON=/home/fdmr/venv/bin/python
FDMR_GEFS_ARCHIVE=/srv/fdmr-data/store/gefs
FDMR_GEFS_AREAS=/home/fdmr/gefs-code/gefs-areas.json
FDMR_GEFS_HOST=bay-compute
```

The two area JSON files must describe exactly the same production
catchments, including sampling geometry. A matching site name alone is
insufficient; import checks the area fingerprint. Keep area changes in a
new, recorded release. Do not repair a mismatch by editing archive
manifests.

Compute uses its existing environment with NumPy and ecCodes for GRIB
decoding. Import/export need NumPy but neither ecCodes nor `fdmr_py`.
Do not change the runner's native model or shared numerical packages to
install this collection-only feed. Both services set
`OPENBLAS_NUM_THREADS=1` and `PYTHONDONTWRITEBYTECODE=1`.

## Install and commission

Stage the pinned source first. The service entry scripts under
`/home/fdmr/gefs-code/runner/compute/` must be executable. Install
`gefs-export.sh` as executable `/home/fdmr/bin/fdmr-gefs-export` on compute.
It reads the root-controlled configuration and invokes the pinned Python
module; it must emit only the binary archive on stdout. Diagnostics belong
on stderr. Create the archive/cache directories with `fdmr` ownership and
private permissions before starting services: their systemd write
allowlists require those paths to exist.

Install `fdmr-gefs-collect.service` and `.timer` on compute, and
`fdmr-gefs-sync.service` and `.timer` on CT705. Validate shell syntax and
run `systemd-analyze verify` on each host's units before `daemon-reload`.
Keep the previously deployed source and unit/configuration copies for
rollback. Existing archive contents are evidence and stay in place.

On compute, check the research queue and `fdmr-compute@2` first. If it is
running a job, let that job finish before stopping the worker. Then:

```sh
systemctl stop fdmr-compute@2.service
systemctl disable fdmr-compute@2.service
systemctl daemon-reload
systemctl start fdmr-gefs-collect.service
systemctl enable --now fdmr-gefs-collect.timer
```

The one-shot start waits for completion or failure. Its maximum run time
is 30 minutes. It may reuse a previously completed eligible archive;
inspect the recorded issue and capture time rather than treating every
successful service invocation as a new weather cycle.

Before starting CT705 sync, verify `fdmr` can use `bay-compute` with its
existing key and a preverified `known_hosts` entry. `StrictHostKeyChecking`
is deliberately enabled; do not disable it to make commissioning pass.
The runner's home is read-only inside the service, so SSH cannot create
its first host-key record there.

On CT705:

```sh
systemctl daemon-reload
systemctl start fdmr-gefs-sync.service
systemctl enable --now fdmr-gefs-sync.timer
```

Record the successful service results, imported issue, 31 members,
384-hour coverage, exact area fingerprint, source manifest hash, array
hash, `complete_at` and first `imported_at`. Repeat the sync and confirm
the original receipt time is unchanged. Confirm the regional weather
switch remains false and the live publication cycle is unaffected.
Check that research worker 1 is active or deliberately borrowed by one
recorded research job, research worker 2 is inactive and disabled, and
both weather timers are enabled on their respective hosts.

## Scheduling, age and failed transfers

Collection retries at minutes 20 and 50 of each hour, with up to 30 seconds
of jitter. The collector first probes the day-16 control and final-member
index endpoints for an issue at least six hours old. That probe is only
a readiness hint: all 31 members and every six-hour interval through
384 hours must validate before a cycle becomes complete. A failed or
partial attempt may retain raw downloads for retry; it is not eligible
for export. The same systemd service does not overlap itself.

CT705 imports every 15 minutes, also with up to 30 seconds of jitter.
The SSH call has a 120-second timeout and the whole service a 150-second
limit. Bash `pipefail` propagates an SSH/export failure. Neither timer is
part of the live model cycle, so a compute outage or failed import does
not hold that cycle open.

Transfers contain exactly two regular files, `manifest.json` and
`precipitation.npz`, within a 16 MiB limit. Import rejects path traversal,
symlinks, duplicate entries, bad hashes, wrong members or catchments,
incomplete coverage and future capture timestamps. It validates array
structure before atomically renaming the staged cycle into the cache.
An identical repeat preserves first receipt; a conflicting replacement
is rejected. Existing valid cycles survive a failed import.

Having a file on disk does not make it current. Operational eligibility
requires all of the following at the requested cutoff:

- Full member and time coverage for the requested catchments.
- Issue, completed capture and local first import no later than cutoff.
- An issue no more than 48 hours old and actual coverage to the requested
  end of the 336-hour outlook.

The default exporter selects an eligible cycle using the current time
and the full requested horizon. If none exists, it fails explicitly;
it does not relabel an old issue, mix issues or fill missing rain with
zero. Consumers must also apply eligibility checks to already imported
cycles. An explicit old `--issue` export is a research operation and
does not grant historical operational eligibility. Never backdate a
capture or import receipt.

Use `systemctl status`, `systemctl list-timers` and the services' journals
to distinguish failed downloads, stale archives, SSH failures and rejected
imports. Check disk use with `du` and free space with `df`: raw GRIB and
index evidence accumulates on compute, while CT705 retains compact
cycles only. These services do not implement automatic retention.
Define and record a retention/backup policy before deleting evidence;
preserve any cycle used in an experiment or issued-forecast contest.

## Temporarily borrowing the second research slot

This is an explicit capacity handoff, not an extra concurrent slot.
Stop the collection timer, then let an active collector finish. Verify
`fdmr-gefs-collect.service` is inactive before starting
`fdmr-compute@2.service`. Start worker 2 temporarily; do not enable it
for boot while the weather reservation remains the normal arrangement.
The runner sync timer may continue importing the last eligible complete
cycle; once it becomes stale, sync fails without changing live forcing.

After the research job finishes, stop worker 2 while idle, confirm it is
disabled, and restart the collection timer. Check the next collection
and import receipts. A missed collection period must remain visible in
the archive; it cannot be reconstructed later as an on-time capture.

For rollback, stop the two weather timers and wait for their services to
finish, restore the recorded pinned source and unit/configuration files,
then recommission. Do not delete imported cycles or alter their receipt
times. Restart worker 2 only if the weather reservation has explicitly
ended. Production weather consumption remains disabled throughout this
collection-only rollout and rollback.

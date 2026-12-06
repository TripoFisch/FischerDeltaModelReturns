# Bay–Delta research compute worker

This worker runs frozen research jobs on a separate Linux machine. The
existing runner continues to fetch observations, run live cycles and publish
the website. A completed research job returns files and provenance for
review; it does not replace the live forecast or enable assimilation.

The job kind `river-operations` replays the fixed April 2026
Keswick-to-Delta diagnostic. It is an offline operations hindcast using
measured future releases and tributaries, not an as-issued forecast or a
general arbitrary-event runner. Its inputs and limitations are described in
[the experiment README](../../tools/validation/river_operations/README.md).

`river-budget` adds simultaneous covered-volume accounting and prespecified
tributary travel-time sensitivities on the same event. `river-budget-components`
adds the explicitly exploratory Feather/Bear-only and American-only diagnosis.
Both require a frozen transit plan and its hash-verified historical geometry
evidence. See [methods and results](../../tools/validation/river_budget/README.md)
and the [combined quality report](../../docs/quality/river-budget-and-salinity-events.md).

The queue belongs to the compute machine's local filesystem. The existing
runner submits bundles, reads status and collects results over authenticated
SSH. Nothing mounts or shares the live observation SQLite database. This is
separate from the existing public what-if queue: that queue's local locks,
live inputs and publisher are not a distributed execution interface.

## Proxmox container and storage

**Reviewed shared-host profile, December 4, 2026:** Bay CT 100 receives 36 GiB,
32 visible logical CPUs, a 10-CPU-time ceiling and `cpuunits: 25`. CFD CT 101
retains its existing 80 GiB, 24 visible CPUs and `cpuunits: 100`. On the measured
124.94 GiB host this leaves about 8.94 GiB outside the containers' memory
ceilings. CPU weights favor CFD under contention; they do not reserve physical
cores. The intended Bay workload is up to eight numerical processes plus its
one-CPU queue and one-CPU weather support. The 10-CPU ceiling allows bounded
borrowing when CFD is quieter. This replaces the temporary 64 GiB / 25.6-CPU
Bay allocation and 56 GiB / 24-CPU research slice; it does not resize CFD.

The durable application profile is [resource-profile.json](resource-profile.json),
installed by [resource_profile.py](resource_profile.py). These are aggregate
limits, not independent budgets that may be added again:

| Group | CPU ceiling | Memory high / maximum | Concurrency |
|---|---:|---:|---|
| Managed Bay workloads, `fdmr.slice` | 10 | 30 / 32 GiB | Shared ancestor of every group below |
| Research, `fdmr-research.slice` | 8 | 20 / 22 GiB | At most eight one-thread numerical processes; memory may require fewer |
| Queue, `fdmr-queue.slice` | 1 | 7 / 8 GiB | Keep only worker `@1` enabled |
| GEFS, `fdmr-weather.slice` | 1 | 1.5 / 2 GiB | One collector; its four bounded HTTP/decode workers remain |

The remaining 4 GiB inside CT 100 is for the container's services and other
overhead. All workload groups have zero swap. Worker and GEFS drop-ins place
them under the common parent; the historical `fdmr-research-hour.slice` also
gets the 8-CPU / 22-GiB cap. The installer clamps its old transient override,
so an old 56-GiB setting cannot escape the new parent budget after installation
or reboot. Existing model code, native bindings, queue inputs and caches are
not replaced by this resource-profile change.
Arbitrary commands started directly over SSH are not automatically placed in
these slices; only the enclosing container cap protects them. Launch research
through the prescribed slice instead of treating SSH as another compute slot.

Every numerical process must use one OpenMP/BLAS/MKL/NumExpr/BLIS/Accelerate/Rayon
thread. The installer writes these settings into both services and into
`/etc/fdmr-research.env` for research launches. Limit process count explicitly:
historical replay launchers default to 24 workers, so pass `--workers 8` or less
without editing their frozen scientific source. Sum **declared memory ceilings**
before launch: eight 1.5-GiB jobs fit; two 8-GiB jobs fit; three 8-GiB jobs do not.
A 32-GiB research job does not fit this allocation, even when currently idle.
Chunk or reduce its working set, or obtain a revised shared-host budget.
The cgroups enforce aggregate ceilings; they are not a memory-aware queue
scheduler. The profile's `job_budget` helper checks this arithmetic, but operators
must reserve the budget across simultaneous launches. Keep GEFS active and do
not borrow its reserved memory for an experiment.

For a bounded research service, use `Slice=fdmr-research-hour.slice`, a per-job
`CPUQuota` and `MemoryMax` within the remaining research budget,
`MemorySwapMax=0`, and `EnvironmentFile=/etc/fdmr-research.env`. For
`Type=oneshot`, use `TimeoutStartSec`; `RuntimeMaxSec` does not bound that
start operation. Record source hashes, runtime and peak memory for each batch.

### Apply the profile without interrupting work

Stage a complete source archive from a commit already merged into main in a
separate deployment directory; do not overwrite `/home/fdmr/fdmr`, whose source
and native runtime are tied to queue bundles. The default command only prints
the intended files and limits:

```sh
/home/fdmr/venv/bin/python "$PROFILE_SOURCE/runner/compute/resource_profile.py"
```

Stop new queue submissions, let queued/running jobs finish, then stop the idle
worker. Wait for research processes to finish; retained `active (exited)` units
with zero tasks do not block installation. The installer refuses to stop a
worker or research job itself. Once those preconditions hold, as container root:

```sh
systemctl stop fdmr-compute@1.service
/home/fdmr/venv/bin/python "$PROFILE_SOURCE/runner/compute/resource_profile.py" \
  --apply --commit "$FDMR_DEPLOY_COMMIT"
```

The installer verifies all staged source bytes and exact main ancestry using
`runner/require_main.py` before changing anything. It pauses the GEFS timer,
waits up to 30 minutes for an existing collection to finish, and restores the
timer's prior active state even if installation fails. It never kills the
collector. A timeout requires retrying after the collection completes. It
backs up replaced configuration, checks effective systemd limits and records
`/var/lib/fdmr/resource-profile/applied.json`. Workers remain stopped.

**Order matters:** apply these application caps first. Then use the reviewed
host-only [apply_proxmox_budget.py](apply_proxmox_budget.py) on `private` to
verify the actual cgroups, reclaim idle cache if needed and lower CT 100's
memory/CPU allocation. Only after that verification, restart worker `@1` and
check the GEFS timer. Do not stop CFD or alter its allocation.

```sh
systemctl enable --now fdmr-compute@1.service
systemctl is-active fdmr-gefs-collect.timer
systemctl show fdmr-compute@1.service fdmr-gefs-collect.service \
  -p Slice -p ControlGroup -p CPUQuotaPerSecUSec -p MemoryHigh -p MemoryMax
```

Require the worker under `/fdmr.slice/fdmr-queue.slice` and each new GEFS
collection under `/fdmr.slice/fdmr-weather.slice`, with all four group limits
matching the receipt. Check live work and journals before enabling any more
slots. No model or website deployment is part of this change.

On the shared A9 Mega with 128 **GB** RAM, use an unprivileged Debian 13 LXC
system container dedicated to Bay–Delta compute. The Bay model receives the
following original shared-host limits, retained here as the commissioning
baseline; the dated shared-host profile above supersedes it:

| Resource | Initial allocation |
|---|---|
| CPU | `cores: 8`, `cpulimit: 8`; up to 8 logical CPUs and 8 CPUs of aggregate time, with no manual pinning initially |
| RAM | `memory: 32768` (32 GiB ceiling); leave host, cache and other-guest budgets intact |
| Swap | `swap: 2048` (2 GiB container allowance); worker services retain a zero-swap limit |
| System disk | 200 GiB container root disk on the 2 TB boot SSD |
| Compute data | Initially a 2 TiB Proxmox-managed volume on the 4 TB data SSD, mounted at `/srv/fdmr-compute` |
| Network | Wired LAN and a stable address/DNS name reachable from the existing runner |
| GPU | No passthrough required for the initial CPU workloads |

Container CPU and memory settings are limits, not dedicated physical cores
or reserved RAM. The container shares the host kernel and CPU; there is no
VM CPU-type setting such as `host`. Keep `unprivileged: 1` and enable
`features: nesting=1` for the systemd service isolation used below. Nesting
exposes additional host procfs/sysfs information to the container, so retain
the normal Proxmox AppArmor/seccomp policy. See the
[container configuration options](https://github.com/proxmox/pve-docs/blob/master/generated/pct.conf.5-opts.adoc)
and [container resource controls](https://github.com/proxmox/pve-docs/blob/master/pct.adoc).

A Debian 13 VM remains an alternative if stronger kernel isolation is
required or the host cannot support the worker's namespace/cgroup controls.
For that alternative, start with 8 vCPUs using CPU type `host` and 32 GiB
fixed guest memory, then follow the same worker and storage checks below.

The research-only commissioning used two worker slots, each capped at one CPU
and 8 GiB. The standing [GEFS collector](GEFS.md) and current shared-host profile
supersede that arrangement: keep research worker `@1` enabled and `@2` disabled.
Additional queue workers would share the same one-CPU / 8-GiB queue cap; they
do not add capacity. Use the separately budgeted research group for parallel
experiments. More slots or a larger single job need a revised explicit budget.
Do not automatically expand the container's CPU, RAM or swap limits: any
increase requires agreement on the shared host's resource budget.
Identical bundles deduplicate within one queue. For repeated benchmark runs,
use a separate temporary queue for each repetition, record its runtime, and
run one manual worker per queue. The normal service instances all share
`/srv/fdmr-compute`; submitting the same bundle there eight times runs it once.

GEEKOM lists the Mega's memory as onboard LPDDR5x and qualifies SSDs up to
4 TB per M.2 slot. The planned 2 TB boot and 4 TB data drives fit those
published per-slot capacities.
[GEEKOM hardware specifications](https://help.geekompc.com/hc/en-us/articles/18180136790031-GEEKOM-A9-Mega-AI-Mini-PC-Specifications-and-Comparison)

Provision the data SSD through Proxmox storage before installing the queue.
Use a managed Linux volume for the container mount, with an explicit backup
policy: `backup=1` includes it in container backups; `backup=0` requires a
separate archive/restore process. For large reproducible scratch jobs,
`backup=0` is reasonable only after accepted results, input bundles and
irreplaceable source archives have a verified backup elsewhere. A host bind
mount's contents are not included by `vzdump`. See
[Proxmox mount points and backups](https://github.com/proxmox/pve-docs/blob/master/pct.adoc#mount-points).

Keep large inputs and working files on this volume. Do not format or reuse
an existing data disk until its contents and erase authorization have been
checked. The 2 TB and 4 TB drives do not provide redundant copies merely
because they occupy the same host.

## Install the compute environment

These commands run **inside the compute container**, not on the Proxmox
host. They install the compute environment only; do not run the main
runner's schedule or web installation scripts here.

As **root**, verify the data mount before creating or receiving any jobs:

```sh
findmnt --mountpoint /srv/fdmr-compute --output TARGET,SOURCE,FSTYPE,OPTIONS
df -h /srv/fdmr-compute
```

Require the expected separate Linux data volume, writable and with the
planned capacity. A directory on the 200 GiB root disk is not sufficient.
Confirm the backing volume and backup flag against `pct config CTID` on the
Proxmox host; `CTID` is the local container ID. If the mount is missing, stop
here and repair it. `RequiresMountsFor=` in the service resolves mount
dependencies but does not prove that the intended data volume was attached.

Then install packages and create the service account:

```sh
apt-get update
apt-get install -y python3 python3-venv python3-dev build-essential pkg-config curl git openssh-server util-linux iproute2
adduser --disabled-password --gecos "" fdmr
install -d -o fdmr -g fdmr -m 0750 /srv/fdmr-compute /srv/fdmr-compute/runtime-data
```

As **fdmr**, install Rust using the project's existing toolchain procedure,
then clone and check out the exact reviewed commit used to prepare bundles:

```sh
curl https://sh.rustup.rs -sSf | sh -s -- -y
. "$HOME/.cargo/env"
git clone https://github.com/TripoFisch/FischerDeltaModelReturns.git /home/fdmr/fdmr
cd /home/fdmr/fdmr
git checkout --detach REVIEWED_COMMIT_SHA
python3 -m venv /home/fdmr/venv
/home/fdmr/venv/bin/pip install -e ./python ./crates/fdmr-py
/home/fdmr/venv/bin/python -c 'import fdmr_py; print(fdmr_py.__file__)'
/home/fdmr/venv/bin/python -m fdmr_runner.compute record-runtime /srv/fdmr-compute
```

Replace `REVIEWED_COMMIT_SHA` with the approved immutable revision. The
editable Python install lets noninteractive SSH commands find the checkout's
trusted validation tools, while the compiled binding is built from that
same checkout. Rebuild the binding when its Rust sources or build options
change. Do not copy a native binary from another checkout and assume Python
ABI compatibility establishes scientific equivalence.

`record-runtime` records the source fingerprint, native-binary hashes and
installed package versions. Workers verify that receipt and the job's source
fingerprint before execution. Recreate it after a reviewed environment change;
recording a different binary is not a substitute for rebuilding it from the
reviewed source and verifying its results.

No HYDRO/QUAL build, Node, viewer build or GPU runtime is required for the
initial river diagnostic. The Python native binding is still required by
the diagnostic's current imports. The three river kinds above are the queue's
allowlisted workloads. Own-solver salinity replays use a separately frozen
[portable package](../../tools/validation/assimilation/README.md#portable-conditional-event-replays)
and capped research processes; they are not an additional queue job kind.
The packager captures transitive DSM2/DSS and HDF5 operating-rule inputs and
the private `dsstool` runtime. Copying a run directory containing absolute paths
is insufficient. Neither workflow reads the live runner store during execution.

## Connect the existing runner

Proxmox host SSH is an administration connection for storage and container
configuration. Job submission instead connects from the existing runner's
`fdmr` account directly to the compute container's `fdmr` account. Host root
SSH working does not establish this path.

Use a key belonging to the existing runner's `fdmr` account and install only
its public key into the compute container's `fdmr` account. Configure the
alias in the existing runner's `/home/fdmr/.ssh/config`:

```sshconfig
Host bay-compute
    HostName COMPUTE_CONTAINER_ADDRESS
    User fdmr
    IdentityFile ~/.ssh/id_ed25519_compute
    IdentitiesOnly yes
```

Verify the container's host key on the first interactive connection, then
check the noninteractive path **as `fdmr` on the existing runner**:

```sh
ssh -o BatchMode=yes bay-compute /home/fdmr/venv/bin/python --version
```

Submission, status and collection use this SSH account. The worker exposes
no HTTP endpoint and needs no public route. Avoid granting this account
write access to the existing runner's live publication or observation store.

## Start worker slots

Install the service template as **root inside the compute container**:

```sh
install -m 0644 /home/fdmr/fdmr/runner/compute/fdmr-compute@.service /etc/systemd/system/
systemctl daemon-reload
systemd-analyze verify /etc/systemd/system/fdmr-compute@.service
```

Each instance runs one continuous queue worker. Its child processes share a
one-CPU quota and an 8 GiB memory ceiling, and numerical libraries are limited
to one thread. The service requests a private network namespace and allows
writes to the compute queue and its private temporary directory. Input
preparation, SSH transfer and collection run outside that restricted service.

Queue one frozen commissioning case using the commands below, then start
one slot without enabling it at boot:

```sh
systemctl start fdmr-compute@1.service
systemctl status fdmr-compute@1.service
journalctl -u fdmr-compute@1.service -n 100 --no-pager
```

On LXC, a unit parsing successfully or a manual Python job completing does
not establish that service isolation works. Inspect the running slot as
container root:

```sh
worker_pid=$(systemctl show fdmr-compute@1.service -p MainPID --value)
test "$worker_pid" -gt 1 || exit 1
readlink /proc/1/ns/mnt /proc/"$worker_pid"/ns/mnt
readlink /proc/1/ns/net /proc/"$worker_pid"/ns/net
nsenter -t "$worker_pid" -m -- findmnt -T /home/fdmr/fdmr -o TARGET,OPTIONS
nsenter -t "$worker_pid" -m -- findmnt -T /srv/fdmr-compute -o TARGET,OPTIONS
nsenter -t "$worker_pid" -n -- ip -brief link
worker_cgroup=$(systemctl show fdmr-compute@1.service -p ControlGroup --value)
test -n "$worker_cgroup" || exit 1
cat "/sys/fs/cgroup$worker_cgroup/cpu.max"
cat "/sys/fs/cgroup$worker_cgroup/memory.high"
cat "/sys/fs/cgroup$worker_cgroup/memory.max"
cat "/sys/fs/cgroup$worker_cgroup/memory.swap.max"
cat "/sys/fs/cgroup$worker_cgroup/pids.max"
```

Require separate mount and network namespaces from container PID 1, a
read-only checkout, a writable queue, and only loopback in the worker's
network namespace. The cgroup values must enforce one CPU of quota per
period, 7 GiB memory high, 8 GiB memory maximum, zero swap and 128 tasks.
The container's parent limits still apply to all slots together. Check
journals for namespace/permission failures and confirm the queued case
finishes under this actual unit. Keep the unprivileged container and unit
protections; fix the host/container configuration or use the VM alternative
if they cannot operate. Do not remove isolation just to make a job start.
See systemd 257's [execution isolation](https://www.freedesktop.org/software/systemd/man/257/systemd.exec.html)
and [resource controls](https://www.freedesktop.org/software/systemd/man/257/systemd.resource-control.html).

After these checks, the first-case scientific comparison and the
interruption/retry check below pass, enable the single queue slot:

```sh
systemctl enable --now fdmr-compute@1.service
```

The worker polls every five seconds when idle. Its job deadline defaults to
one hour and bounds each computation; stopping the service also stops its
process group through systemd's control group. A killed or
failed attempt must remain visible in job history. Retry a failed job only
after inspecting its failure; do not turn repeated out-of-memory failures
into an automatic retry loop.

```sh
systemctl status fdmr-compute@1.service fdmr-compute@2.service
journalctl -u fdmr-compute@1.service -n 100 --no-pager
systemctl stop fdmr-compute@1.service fdmr-compute@2.service
```

To increase concurrency, agree its resource budget and check aggregate
memory, CPU, disk activity and sustained temperature before enabling more
numbered instances. Keep the container within its agreed limits. To update the
environment, drain or stop all slots, install the reviewed revision and its
matching binding, run commissioning again, then restart the slots. Existing
bundles tied to a different code identity must not silently run on the new
environment.

## Submit and collect a frozen river replay

Run on the existing runner from its reviewed checkout. `FROZEN_EVENT_DATA`
is the complete April event input directory described by the experiment
README; `BUNDLE` and `RESULTS` are new paths in scratch/output storage.

```sh
/home/fdmr/venv/bin/python -m fdmr_runner.compute prepare river-operations BUNDLE.tar.gz \
  --region /home/fdmr/fdmr/regions/sf-bay-delta --data FROZEN_EVENT_DATA
/home/fdmr/venv/bin/python -m fdmr_runner.compute submit BUNDLE.tar.gz \
  --host bay-compute --queue /srv/fdmr-compute
/home/fdmr/venv/bin/python -m fdmr_runner.compute remote-status JOB_ID \
  --host bay-compute --queue /srv/fdmr-compute
/home/fdmr/venv/bin/python -m fdmr_runner.compute collect JOB_ID RESULTS \
  --host bay-compute --queue /srv/fdmr-compute
```

Use the returned job ID for later commands. Preparing a bundle snapshots
the scientific inputs; the worker never reads the original live database.
After investigating a failed or interrupted attempt, explicitly queue its
next attempt on the compute container with:

```sh
/home/fdmr/venv/bin/python -m fdmr_runner.compute retry /srv/fdmr-compute JOB_ID
```

For the covered-budget comparison, first prepare a new frozen dataset using
`tools/validation/river_budget/prepare_data.py --help`; the original April
snapshot remains unchanged. Then replace the preparation command with:

```sh
/home/fdmr/venv/bin/python -m fdmr_runner.compute prepare river-budget BUNDLE.tar.gz \
  --region FROZEN_REGION --data PREPARED_EVENT_DATA \
  --transit-plan tools/validation/river_budget/transit_plan.toml
```

Use `river-budget-components` with the same inputs for the post-primary
component diagnosis. Submission, status and collection are identical. A
successful job means complete outputs and matching comparison cohorts; it
does not mean an improvement. Keep all cases, including the Freeport regressions.

Keep the bundle and its source/code provenance with the collected results.
Review scientific output separately from job completion: a successful
operations hindcast still has the experiment's documented physical limits.
Jobs and their attempt history are retained; this increment does not prune
the queue automatically. Monitor free space and archive accepted results
before any deliberate operator cleanup.

## Commissioning and promotion

1. Verify the data volume, backup policy, native import, source identity and
   expected runtime versions. Verify the actual service's namespace and
   cgroup behavior, not only the unit syntax or a manual process.
2. Run one frozen river case on the existing runner and the worker. Compare
   predicted time arrays, numerical scores, input hashes and output coverage;
   relocation-only path fields may differ. Record any numerical tolerance
   and its justification before accepting cross-build differences.
3. Stop a worker during a scratch test and verify interrupted status,
   retained logs, exclusive ownership and an explicit retry. An unfinished
   upload or failed job must not become a successful result.
4. Measure one and two concurrent jobs. Record elapsed time, peak memory,
   total jobs per hour and thermal behavior. Test higher concurrency only
   with an agreed resource budget that leaves room for container overhead;
   host capacity alone does not authorize a larger Bay model allocation.
5. Collect and independently review the first remote results. Keep live
   forecast publishing on the existing runner throughout this rollout.

This setup increases the number of independent events and ensemble cases we
can test. It does not extend missing forecast inputs, validate flood behavior
by itself, or establish that a longer displayed forecast has useful skill.

## Finite salinity verification experiment

The December 2026 frozen salinity contest has a bounded hourly observation
verification job, separate from forecast production. After merging source to
`main`, `install_salinity_verification.py --source-commit FULL_SHA` installs it on
the Bay compute container. Run the installer as root from that commit's source.
It verifies fresh GitHub main ancestry and exact script/template bytes, checks
the shared 8-CPU/22-GiB/zero-swap ceiling, refuses existing experiment directories
or units, and requires a successful first capture before enabling the timer.

The service has a one-CPU/2-GiB/zero-swap cap inside the shared research slice.
Only its capture directory is writable; frozen forecasts and source remain
read-only. The calendar ends on December 21, 2026 at 07:05 UTC and the capture
code refuses network work from 08:00 UTC onward. Source identity, raw observations,
revisions, matched scores and the deployment receipt stay under
`/srv/fdmr-compute/research/salinity-live-verification-20261206w-v2/`.
The original manually captured evidence remains in its separate v1 directory.
See `tools/validation/salinity_live_verification/README.md` for the observation
contract and reproducible first-capture results.

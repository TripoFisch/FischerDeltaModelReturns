# Bay–Delta research compute worker

This worker runs frozen research jobs on a separate Linux machine. The
existing runner continues to fetch observations, run live cycles and publish
the website. A completed research job returns files and provenance for
review; it does not replace the live forecast or enable assimilation.

The first job kind, `river-operations`, replays the fixed April 2026
Keswick-to-Delta diagnostic. It is an offline operations hindcast using
measured future releases and tributaries, not an as-issued forecast or a
general arbitrary-event runner. Its inputs and limitations are described in
[the experiment README](../../tools/validation/river_operations/README.md).

The queue belongs to the compute machine's local filesystem. The existing
runner submits bundles, reads status and collects results over authenticated
SSH. Nothing mounts or shares the live observation SQLite database. This is
separate from the existing public what-if queue: that queue's local locks,
live inputs and publisher are not a distributed execution interface.

## Proxmox VM and storage

For the proposed A9 Mega with 128 **GB** RAM, start with one Debian 13 VM:

| Resource | Initial allocation |
|---|---|
| CPU | 12–16 vCPUs, CPU type `host`; no CPU pinning initially |
| RAM | 64–96 GB fixed guest memory; leave host memory for Proxmox and storage caches |
| System disk | A modest VM system disk on the 2 TB SSD; leave room for builds and updates |
| Compute data | A separate local data disk backed by the 4 TB SSD, mounted at `/srv/fdmr-compute` |
| Network | Wired LAN and a stable address/DNS name reachable from the existing runner |
| GPU | No passthrough required for the initial CPU workloads |

Choose the RAM allocation before benchmarking. More worker slots need both
CPU and memory headroom; 32 hardware threads do not imply 32 equally fast
independent solver runs. Start with two single-CPU worker slots, then measure
four and eight using the same frozen inputs. A larger single job can use a
separately configured slot after its memory and scaling have been measured.
Identical bundles deduplicate within one queue. For repeated benchmark runs,
use a separate temporary queue for each repetition, record its runtime, and
run one manual worker per queue. The normal service instances all share
`/srv/fdmr-compute`; submitting the same bundle there eight times runs it once.

GEEKOM lists the Mega's memory as onboard LPDDR5x and qualifies SSDs up to
4 TB per M.2 slot. The planned 2 TB boot and 4 TB data drives fit those
published per-slot capacities.
[GEEKOM hardware specifications](https://help.geekompc.com/hc/en-us/articles/18180136790031-GEEKOM-A9-Mega-AI-Mini-PC-Specifications-and-Comparison)

Keep large input bundles and working files on the compute disk. Copy accepted
results and irreplaceable source archives to the existing backup system
before pruning scratch data. The 2 TB and 4 TB drives are not redundant
copies of each other merely because they occupy the same host.

## Install the compute environment

These commands are for a new VM. They install the compute environment only;
do not run the main runner's schedule or web installation scripts here.

As **root**:

```sh
apt-get update
apt-get install -y python3 python3-venv python3-dev build-essential pkg-config curl git openssh-server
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
the diagnostic's current imports. `river-operations` is the only supported
job kind in this increment. Own-solver salinity replay needs a separate
portability increment for transitive DSM2/DSS and HDF5 operating-rule paths,
as well as `dsstool`; copying a run directory containing absolute paths is
insufficient.

## Connect the existing runner

Use an SSH key belonging to the existing runner's `fdmr` account and install
only its public key into the compute VM's `fdmr` account. Give the connection
a local SSH alias such as `bay-compute`:

```sshconfig
Host bay-compute
    HostName COMPUTE_VM_ADDRESS
    User fdmr
    IdentityFile ~/.ssh/id_ed25519_compute
    IdentitiesOnly yes
```

Verify the host key on the first interactive connection, then check the
noninteractive path:

```sh
ssh -o BatchMode=yes bay-compute /home/fdmr/venv/bin/python --version
```

Submission, status and collection use this SSH account. The worker exposes
no HTTP endpoint and needs no public route. Avoid granting this account
write access to the existing runner's live publication or observation store.

## Start worker slots

After the runtime and a packaged replay have passed the commissioning checks
below, install the service template as **root** on the compute VM:

```sh
install -m 0644 /home/fdmr/fdmr/runner/compute/fdmr-compute@.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable --now fdmr-compute@1.service fdmr-compute@2.service
```

Each instance runs one continuous queue worker. Its child processes share a
one-CPU quota and an 8 GB memory ceiling, and numerical libraries are limited
to one thread. The service has no external network and can write only to
the compute queue and its private temporary directory. Input preparation,
SSH transfer and result collection run outside that restricted service.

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

To increase concurrency, enable additional numbered instances after checking
aggregate memory, CPU, disk activity and sustained temperature. To update the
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
Before enabling the services, execute the queued commissioning case on the
compute VM as **fdmr**:

```sh
/home/fdmr/venv/bin/python -m fdmr_runner.compute work /srv/fdmr-compute --once
```

After investigating a failed or interrupted attempt, explicitly queue its
next attempt on the compute VM with:

```sh
/home/fdmr/venv/bin/python -m fdmr_runner.compute retry /srv/fdmr-compute JOB_ID
```

Keep the bundle and its source/code provenance with the collected results.
Review scientific output separately from job completion: a successful
operations hindcast still has the experiment's documented physical limits.
Jobs and their attempt history are retained; this increment does not prune
the queue automatically. Monitor free space and archive accepted results
before any deliberate operator cleanup.

## Commissioning and promotion

1. Verify native import, source identity and the expected runtime versions.
2. Run one frozen river case on the existing runner and the worker. Compare
   predicted time arrays, numerical scores, input hashes and output coverage;
   relocation-only path fields may differ. Record any numerical tolerance
   and its justification before accepting cross-build differences.
3. Stop a worker during a scratch test and verify interrupted status,
   retained logs, exclusive ownership and an explicit retry. An unfinished
   upload or failed job must not become a successful result.
4. Measure one, two, four and eight concurrent jobs. Record elapsed time,
   peak memory, total jobs per hour and thermal behavior. Select concurrency
   from those results, not from the processor's advertised thread count.
5. Collect and independently review the first remote results. Keep live
   forecast publishing on the existing runner throughout this rollout.

This setup increases the number of independent events and ensemble cases we
can test. It does not extend missing forecast inputs, validate flood behavior
by itself, or establish that a longer displayed forecast has useful skill.

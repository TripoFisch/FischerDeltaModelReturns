# Deployment capacity and shutdown handoff — December 6, 2026

Deployment is deferred. No infrastructure, runtime path, service, timer, archive retention or live release was changed during this review. No relocation helper was completed or executed. The science source and evidence should be preserved on the research branch for later review; this document is not deployment approval.

## Capacity observed at 13:34–13:35 UTC

| Location | Available bytes | Relevant current allocation |
|---|---:|---|
| CT705 root | 7,167,848,448 | source 9,160,908,800; generated `ui/dist` 2,905,149,440 |
| CT705 DATA | 836,286,263,296 | separate executable ext4 mount |
| CT703 notebook filesystem | 2,259,787,776 | current notebook 2,900,303,872 |

The official CT705 wrapper requires regular `/home/fdmr/fdmr` and exact regular `/home/fdmr/fdmr-stage-SHA`; symlinked source/staging is rejected. It copies the current app (2,905,161,728 bytes) into the root-backed rollback directory before the official updater builds the new app. Source staging plus new public-to-dist copy, rollback app copy, 2 GiB build scratch and overhead require roughly 14 GB additional root capacity for this release. Exact final-main preflight must recalculate this; these figures are observations and estimates, not a reservation.

The observed deployed main is `f4b5909b3ab81164af39ea74e095f84c468c292e`, app `20261206T114156Z`. Official wrapper SHA-256 is `bce3ce946787a25087a366a98ca90901db00de8ed92c2aad240802a86b5c3065`. Do not weaken its main/source/rollback guards or hardlink mutable source trees to bypass the peak.

## Proposed CT705 solution — not implemented

`/opt/intel/oneapi` allocates 9,237,069,824 bytes. The read-only inventory found 16,551 regular files, 2,294 directories, 104 symlinks, no special or multiply linked files; all entries are root-owned and every symlink resolves within the SDK. No process mapped an SDK library at inspection, and no apt/dpkg/compiler/DSM2 process was observed. DATA has no `noexec` mount flag. The build pins compiler 2023.2.4 and MKL 2023.2.0 and embeds the original `/opt/intel/oneapi/...` runtime path.

A verified copy to DATA, preserving `/opt/intel/oneapi` through its original absolute path, could reclaim about 9.237 GB and raise root availability to about 16.405 GB. Before implementing:

1. Resolve the ownership boundary. DATA's root is owned/writable by `fdmr`; a root-owned SDK child alone can still be renamed/replaced by its parent owner. A plain symlink into that writable ancestry weakens the current root-owned `/opt` boundary. Select and review a protected root-owned target arrangement before copying or changing paths.
2. Preserve every file byte, mode, owner/group and link target; verify complete source/destination inventories and durable receipts. Preserve the original directory until the copy and runtime probes pass.
3. Hold the existing cycle lock for final source revalidation, switch, probes and retirement. Refuse active package-manager activity or mapped SDK processes. Recheck deployed source/app identities under the lock.
4. Probe the pinned `ifx` and deployed DSM2 runtime using the exact reviewed environment after switching, including runtime library resolution. Restore the original directory immediately on failure. Retire only the verified duplicate, with explicit paths and no broad cleanup.
5. Run a fresh exact-main capacity check before staging. Keep current app, source and runtime rollback intact through successful activation.

The existing preservation/retention helpers under local `outputs/overnight-release-20261206/` demonstrate the verification transaction, but their pinned identities are historical. They must not be run unchanged for this release.

## Proposed CT703 retention — not implemented

Protect current `releases/20261206T114227Z` (manifest `7897f6738b084f041d50feb8c7768e0c7dcab88cf01069313c8dbf47276d9fa1`) and its recorded rollback `releases/20261206T080459Z` (manifest `1f531ff2650512f0030300e6e20d3d318a9cd52afc527543b60c09a97005afcb`). The only notebook-root symlink observed was `current`.

Three explicit older candidates are:

| Release | Allocated bytes | Manifest SHA-256 |
|---|---:|---|
| 20261206T064538Z | 1,228,062,720 | `5c1051f8a58e285c098378f652e563f2a3facdaac41162d347de345c0af4a98e` |
| 20261206T010733Z | 895,922,176 | `c8cb333c4d608bd6f3b410ad95ac089d6974e6a43911b7cdc62cb9ee7ae18f0d` |
| 20261205T235104Z | 722,558,976 | `74847dcdd2d5653b1b0556dd7de124e83cee071e359a18f0e0d5edbc2f8e7684` |

Archive directly to CT705 DATA, verify every member byte/hash/mode/owner and the complete directory set, fsync and retain receipts, then recheck all source and protected identities before removing those explicit older directories. Serialize with deployment. These three allocations would raise edge availability to about 5.106 GB; preserve the static website and notebook deployment records. Refresh exact capacity after any retirement and before staging.

## Existing salinity timer during laptop shutdown

Read-only verification at **2026-12-06T13:37:31.797423+00:00** confirms `fdmr-salinity-verification.timer` is enabled, active and persistent on **bay-model**, with next trigger **14:05 UTC**. T13 completed successfully at 13:05; every completion manifest checked valid, all frozen prediction/baseline hashes matched, source/plan/unit bytes were unchanged, and no failed or incomplete attempt was retained.

The systemwide service runs independently of this laptop/chat. It is limited to **1 CPU, 2 GiB RAM, zero swap, one numerical thread and a three-minute timeout**. It captures/retains actual responses and scores elapsed targets only; it does not refit predictions. The calendar runs hourly through **December 21, 07:05 UTC**; code refuses network requests at/after **December 21, 08:00 UTC**. This covers a two-week laptop shutdown, provided the remote server and provider remain available. Persistent timers resume after a server outage but do not fabricate missed observation vintages. No guarantee of future provider/server availability is implied.

Preserve these live dependencies:

- `/srv/fdmr-compute/research/salinity-live-verification-20261206w-v2`
- `/srv/fdmr-compute/research/salinity-contest-20261206v`

The frozen forecast ends December 19, 08:00 UTC (317 hours, the already disclosed 19-hour shortfall); the remaining timer window admits provider delay. Captures after T13 remain later evidence, without automatic notebook publication or model promotion.

Read-only follow-up commands:

```sh
ssh bay-model 'systemctl status fdmr-salinity-verification.timer --no-pager'
ssh bay-model 'systemctl show fdmr-salinity-verification.service -p Result -p ExecMainStatus -p ExecMainExitTimestamp'
ssh bay-model 'journalctl -u fdmr-salinity-verification.service --since "2026-12-06 13:00:00 UTC" --no-pager'
```

Local retained receipts are `outputs/salinity-followup-20261206/timer-shutdown-full-inspection.json`, `timer-shutdown-status.json` and `capacity-review-269/`. Full timer inspection SHA-256: `7a741589236a4ce981433a8df43799bc9a7b9de94b676530a36fb328c1bbcf17`. Capacity runner/edge/runtime receipt hashes: `8ecdcfffa534487fc39f029283e37b40f3fd2518892b6a605b77f63bb58cf4ab`, `8da41396a3490bf92d9aee725cdd674181141944a7af078fd6ed7247fb4c4917`, `8fa4b5ff4f991853653dd9583706c07045c1d6e0531e1a2a99a825e241c65cca`. These local outputs are retained for the next session; the committed salinity package separately contains the portable scientific evidence.

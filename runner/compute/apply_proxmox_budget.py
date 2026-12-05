"""Dry-run-first Bay resource budget on the Proxmox host; never changes CFD.

Run from a complete main-verified source archive as root. --apply additionally
requires --commit. Application resource-profile installation comes first.
Receipts and private configuration backups are retained on every attempted run.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import time
import uuid

GIB = 1024**3
ROOT = Path(__file__).resolve().parents[2]
DESIRED = {"cores": 32, "cpulimit": 10, "cpuunits": 25, "memory": 36864}
CGROUP = Path("/sys/fs/cgroup/lxc")
RECEIPTS = Path("/var/lib/fdmr/proxmox-budget")
LIMITS = ("cpu.max", "cpu.weight", "cpuset.cpus.effective", "memory.max", "memory.high", "memory.swap.max")


def run(argv, timeout=20, check=True):
    """No shell, prompts or unbounded host commands."""
    return subprocess.run(argv, text=True, capture_output=True, timeout=timeout, check=check)


def config_values(text):
    if re.search(r"^\[PENDING\]", text, re.MULTILINE):
        raise ValueError("Pending guest configuration must be resolved before resource changes")
    values = {}
    for line in text.splitlines():
        if line.startswith("["):
            break  # snapshot history is not the live configuration
        if line and not line.startswith("#") and ":" in line:
            key, value = line.split(":", 1)
            values[key.strip()] = value.strip()
    return values


def cpu_count(text):
    cpus = set()
    for part in text.strip().split(","):
        ends = part.split("-")
        first, last = int(ends[0]), int(ends[-1])
        if len(ends) > 2 or last < first or last > 8191:
            raise ValueError("Invalid effective CPU set")
        cpus.update(range(first, last + 1))
    return len(cpus)


def quota(text):
    value, period = text.split()
    if value == "max" or int(period) <= 0:
        raise ValueError("A finite applied CPU quota is required")
    return int(value) / int(period)


def cgroup_state(path):
    names = (*LIMITS, "memory.current", "memory.stat", "memory.events", "cgroup.events")
    return {name: (path / name).read_text().strip() for name in names if (path / name).is_file()}


def snapshot():
    guests = {}
    for kind, folder, cli in (("lxc", "/etc/pve/lxc", "pct"), ("qemu", "/etc/pve/qemu-server", "qm")):
        paths = sorted(Path(folder).glob("*.conf"))
        listed = run([cli, "list"]).stdout
        ids = {line.split()[0] for line in listed.splitlines() if line.split() and line.split()[0].isdigit()}
        if ids != {path.stem for path in paths} or len(paths) > 64:
            raise ValueError("Guest configuration inventory changed or exceeds the bounded audit")
        for path in paths:
            if not path.stem.isdigit():
                raise ValueError("Unexpected guest configuration name")
            raw = path.read_text()
            guests[f"{kind}/{path.stem}"] = {"raw": raw, "values": config_values(raw),
                                              "sha256": hashlib.sha256(raw.encode()).hexdigest()}
    total = next(int(line.split()[1]) * 1024 for line in Path("/proc/meminfo").read_text().splitlines()
                 if line.startswith("MemTotal:"))
    return {"utc": datetime.now(timezone.utc).isoformat(), "host_memory_bytes": total,
            "host_logical_cpus": cpu_count(Path("/sys/devices/system/cpu/online").read_text()),
            "guests": guests, "bay_cgroup": cgroup_state(CGROUP / "100"),
            "cfd_cgroup": cgroup_state(CGROUP / "101")}


def allocation_check(state):
    guests = state["guests"]
    if set(guests) != {"lxc/100", "lxc/101"}:
        raise ValueError("This fixed CPU budget requires exactly Bay100 and CFD101; recalculate if any guest is added")
    bay, cfd = (guests[key]["values"] for key in ("lxc/100", "lxc/101"))
    if int(cfd.get("memory", "0")) != 81920 or int(cfd.get("cores", "0")) != 24:
        raise ValueError("CFD allocation changed; expected 80GiB and 24 logical CPUs")
    if int(bay.get("swap", "-1")) != 2048 or state["host_logical_cpus"] != 32:
        raise ValueError("Expected Bay 2GiB swap and 32 host logical CPUs")
    cfd_actual = state["cfd_cgroup"]
    if (int(cfd_actual["memory.max"]) != 80 * GIB or cfd_actual["cpu.weight"] != "100"
            or cpu_count(cfd_actual["cpuset.cpus.effective"]) != 24):
        raise ValueError("CFD effective allocation/priority differs from the audited profile")
    # Reserve every configured guest's maximum, even when it is stopped. Unknown
    # or dynamic memory syntax is refused rather than guessed from current RSS.
    other_mib = 0
    for name, guest in guests.items():
        value = guest["values"].get("memory", "")
        if not value.isdecimal() or int(value) <= 0:
            raise ValueError(f"Explicit fixed memory allocation required for {name}")
        if name != "lxc/100":
            other_mib += int(value)
    headroom = state["host_memory_bytes"] - (other_mib + DESIRED["memory"]) * 1024**2
    if headroom < 8 * GIB:
        raise ValueError("Other guest allocations leave less than 8GiB host RAM headroom")
    return {"reserved_other_guest_bytes": other_mib * 1024**2, "host_headroom_bytes": headroom}


def application_check(base=None):
    base = CGROUP / "100/ns" if base is None else Path(base)
    common = base / "fdmr.slice"
    research = common / "fdmr-research.slice"
    for path, memory, cpus in ((common, 32 * GIB, 10), (research, 22 * GIB, 8)):
        state = cgroup_state(path)
        if (not state or state.get("memory.max", "max") == "max"
                or int(state["memory.max"]) > memory or quota(state["cpu.max"]) > cpus):
            raise ValueError(f"Required applied application budget is missing or too large: {path}")
    active = []
    escaped = []
    for path in base.rglob("cgroup.events"):
        values = dict(line.split() for line in path.read_text().splitlines())
        if values.get("populated") != "1":
            continue
        group = path.parent
        if "research" in group.name and group.name.startswith("fdmr"):
            active.append(str(group))
        if group.name.startswith("fdmr") and group.name.endswith(".service") and common not in group.parents:
            escaped.append(str(group))
    if active or escaped:
        raise ValueError(f"Research must be idle and FDMR services inside the common budget: research={active}, escaped={escaped}")
    receipt = run(["pct", "exec", "100", "--", "cat", "/var/lib/fdmr/resource-profile/applied.json"]).stdout
    applied = json.loads(receipt)
    if not isinstance(applied, dict) or not applied:
        raise ValueError("Application resource profile receipt is missing")
    return {"common": cgroup_state(common), "research": cgroup_state(research), "installer_receipt": applied}


def same_guests(before, after, include_bay=True):
    def values(state):
        return {name: guest["raw"] for name, guest in state["guests"].items()
                if include_bay or name != "lxc/100"}
    if values(before) != values(after):
        raise ValueError("Guest inventory/configuration changed concurrently; refusing further changes")


def verify_after(before, after):
    same_guests(before, after, include_bay=False)
    allocation_check(after)
    bay = after["guests"]["lxc/100"]["values"]
    original = before["guests"]["lxc/100"]["values"]
    if {k: v for k, v in bay.items() if k not in DESIRED} != {k: v for k, v in original.items() if k not in DESIRED}:
        raise ValueError("Bay non-resource configuration changed unexpectedly")
    if any(float(bay.get(key, "nan")) != value for key, value in DESIRED.items()):
        raise ValueError("Bay configured limits do not match the requested budget")
    actual = after["bay_cgroup"]
    if (quota(actual["cpu.max"]) != 10 or actual["cpu.weight"] != "25"
            or int(actual["memory.max"]) != 36 * GIB or int(actual["memory.swap.max"]) != 2 * GIB
            or cpu_count(actual["cpuset.cpus.effective"]) != 32):
        raise ValueError("Bay effective cgroup limits do not match its configured budget")
    if any(before["cfd_cgroup"].get(key) != after["cfd_cgroup"].get(key) for key in LIMITS):
        raise ValueError("CFD effective controls changed concurrently")


def reclaim_bay_cache():
    path = CGROUP / "100"
    before = cgroup_state(path)
    current = int(before["memory.current"])
    if current <= 32 * GIB:
        return {"needed": False, "before_bytes": current, "after_bytes": current}
    stats = dict(line.split() for line in before["memory.stat"].splitlines())
    if int(stats["anon"]) + int(stats["kernel"]) > 31 * GIB:
        raise ValueError("Bay has too much non-cache memory for a safe shrink; drain workloads first")
    amount = current - 32 * GIB + 256 * 1024**2
    # Kernel-local reclaim only. swappiness=0 excludes anonymous swapping. A
    # bounded child prevents the host orchestrator blocking indefinitely on IO.
    code = "import pathlib,sys; pathlib.Path(sys.argv[1]).write_text(sys.argv[2])"
    run(["/usr/bin/python3", "-c", code, str(path / "memory.reclaim"), f"{amount} swappiness=0"], timeout=30)
    after = cgroup_state(path)
    if int(after["memory.current"]) > 32 * GIB:
        raise ValueError("Bay cache reclaim did not establish 32GiB current-use margin; limits unchanged")
    for key in ("oom", "oom_kill"):
        old = dict(line.split() for line in before["memory.events"].splitlines())
        new = dict(line.split() for line in after["memory.events"].splitlines())
        if new.get(key) != old.get(key):
            raise ValueError("Bay memory event changed during reclaim; do not lower limits")
    return {"needed": True, "requested_bytes": amount, "swappiness": 0,
            "before_bytes": current, "after_bytes": int(after["memory.current"])}


def write_json(path, value):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, indent=2) + "\n")
    tmp.chmod(0o600)
    tmp.replace(path)


def execute(apply, commit, folder, guard):
    record = {"schema": 1, "mode": "apply" if apply else "dry-run", "status": "started",
              "desired_bay": DESIRED, "source_commit": commit, "mutations": []}
    try:
        if apply:
            record["main_verification"] = guard(ROOT, commit)
        before = snapshot()
        record["before"] = before
        for name, guest in before["guests"].items():
            backup = folder / (name.replace("/", "-") + ".conf")
            backup.write_text(guest["raw"])
            backup.chmod(0o600)
        record["allocation"] = allocation_check(before)
        record["application"] = application_check()
        write_json(folder / "receipt.json", record)  # backups and gates before any live resource write
        if not apply:
            record["status"] = "dry-run-passed"
            return record
        same_guests(before, snapshot())
        record["reclaim"] = reclaim_bay_cache()
        if record["reclaim"]["needed"]:
            record["mutations"].append("Bay-only cache reclaim; no process/service stopped")
        latest = snapshot()
        same_guests(before, latest)
        allocation_check(latest)
        application_check()
        if int(latest["bay_cgroup"]["memory.current"]) > 32 * GIB:
            raise ValueError("Bay usage rose above the 32GiB pre-shrink margin")
        record["status"] = "applying"
        write_json(folder / "receipt.json", record)
        command = ["pct", "set", "100", *[part for key, value in DESIRED.items() for part in ("--" + key, str(value))]]
        record["attempted_command"] = command
        write_json(folder / "receipt.json", record)
        run(command, timeout=60)
        record["mutations"].append("Bay100 limits set through pct; CFD and services untouched")
        record["after"] = snapshot()
        verify_after(before, record["after"])
        record["status"] = "applied-and-verified"
        return record
    except Exception as error:
        record["status"] = "failed"
        record["error"] = f"{type(error).__name__}: {error}"
        if apply:
            try:
                record["after_failure"] = snapshot()
            except Exception as inspection:
                record["inspection_error"] = str(inspection)
        record["recovery"] = "Inspect receipt and actual limits. No automatic rollback to RAM-overcommitted limits; no CFD changes or process kills."
        raise
    finally:
        write_json(folder / "receipt.json", record)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="apply after all gates; default only reads and saves receipts")
    parser.add_argument("--commit", help="full main source commit; mandatory with --apply")
    args = parser.parse_args()
    if os.name != "posix" or os.geteuid() != 0:
        parser.error("Run as root on the Proxmox host")
    if args.apply and not re.fullmatch(r"[0-9a-f]{40}", args.commit or ""):
        parser.error("--apply requires an explicit full lowercase main commit SHA")
    import fcntl

    RECEIPTS.mkdir(parents=True, exist_ok=True, mode=0o700)
    if RECEIPTS.is_symlink():
        parser.error("Receipt directory must not be a symlink")
    RECEIPTS.chmod(0o700)
    folder = RECEIPTS / (time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) + "-" + uuid.uuid4().hex[:8])
    folder.mkdir(mode=0o700)
    spec = importlib.util.spec_from_file_location("fdmr_main_guard", ROOT / "runner/require_main.py")
    guard = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(guard)
    with (RECEIPTS / ".lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            result = execute(args.apply, args.commit, folder, guard.verify_source)
        except Exception as error:
            parser.exit(1, f"Resource budget refused: {error}\nReceipt: {folder / 'receipt.json'}\n")
    print(json.dumps({"status": result["status"], "receipt": str(folder / "receipt.json")}))


if __name__ == "__main__":
    main()

"""Host budget gates and failure ordering without privileged host mutations."""
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

FILE = Path(__file__).resolve().parents[2] / "runner/compute/apply_proxmox_budget.py"
SPEC = importlib.util.spec_from_file_location("apply_proxmox_budget", FILE)
budget = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(budget)


def state():
    bay = {"cores": "32", "cpulimit": "25.6", "memory": "65536", "swap": "2048"}
    cfd = {"cores": "24", "memory": "81920", "swap": "4096"}
    cg = {"cpu.max": "2560000 100000", "cpu.weight": "100", "cpuset.cpus.effective": "0-31",
          "memory.max": str(64 * budget.GIB), "memory.high": str(64 * budget.GIB - 128 * 1024**2),
          "memory.current": str(30 * budget.GIB), "memory.swap.max": str(2 * budget.GIB)}
    return {"host_memory_bytes": 125 * budget.GIB, "host_logical_cpus": 32,
            "guests": {"lxc/100": {"values": bay, "raw": "bay original"},
                       "lxc/101": {"values": cfd, "raw": "cfd original"}}, "bay_cgroup": cg,
            "cfd_cgroup": {**cg, "memory.max": str(80 * budget.GIB), "cpu.max": "max 100000",
                           "cpuset.cpus.effective": "0-23", "memory.swap.max": str(4 * budget.GIB)}}


def after_state(before):
    result = deepcopy(before)
    result["guests"]["lxc/100"]["values"].update({k: str(v) for k, v in budget.DESIRED.items()})
    result["guests"]["lxc/100"]["raw"] = "bay requested"
    result["bay_cgroup"].update({"cpu.max": "1000000 100000", "cpu.weight": "25", "memory.max": str(36 * budget.GIB)})
    return result


def test_headroom_gate_and_unknown_memory_are_not_guessed():
    original = state()
    assert budget.allocation_check(original)["host_headroom_bytes"] == 9 * budget.GIB
    original["host_memory_bytes"] = 124 * budget.GIB
    assert budget.allocation_check(original)["host_headroom_bytes"] == 8 * budget.GIB
    original["host_memory_bytes"] -= 1
    with pytest.raises(ValueError, match="headroom"):
        budget.allocation_check(original)
    original["guests"]["lxc/100"]["values"]["memory"] = "current=512,max=1024"
    with pytest.raises(ValueError, match="Explicit fixed memory"):
        budget.allocation_check(original)


def test_new_small_memory_guest_cannot_escape_cpu_budget_gate():
    original = state()
    original["guests"]["qemu/200"] = {"values": {"memory": "1", "cores": "128"}, "raw": "new guest"}
    with pytest.raises(ValueError, match="fixed CPU budget"):
        budget.allocation_check(original)


def test_pending_and_changed_cfd_fail_closed():
    with pytest.raises(ValueError, match="Pending"):
        budget.config_values("memory: 512\n[PENDING]\nmemory: 4096\n")
    assert budget.config_values("memory: 512\n[old-snapshot]\nmemory: 2048") == {"memory": "512"}
    original = state()
    original["guests"]["lxc/101"]["values"]["memory"] = "65536"
    with pytest.raises(ValueError, match="CFD allocation"):
        budget.allocation_check(original)


def group(path, memory, cpus, populated=0):
    path.mkdir(parents=True)
    for key, value in {"memory.max": str(memory), "cpu.max": f"{cpus * 100000} 100000",
                       "cgroup.events": f"populated {populated}\nfrozen 0"}.items():
        (path / key).write_text(value)


def test_installed_parent_caps_idle_research_and_no_escaped_services(monkeypatch, tmp_path):
    common = tmp_path / "fdmr.slice"
    research = common / "fdmr-research.slice"
    group(common, 32 * budget.GIB, 10)
    group(research, 22 * budget.GIB, 8)
    monkeypatch.setattr(budget, "run", lambda args: SimpleNamespace(stdout='{"source_commit":"verified"}'))
    budget.application_check(tmp_path)
    (research / "cgroup.events").write_text("populated 1")
    with pytest.raises(ValueError, match="Research must be idle"):
        budget.application_check(tmp_path)
    (research / "cgroup.events").write_text("populated 0")
    (common / "memory.max").write_text(str(56 * budget.GIB))
    with pytest.raises(ValueError, match="too large"):
        budget.application_check(tmp_path)
    (common / "memory.max").write_text(str(32 * budget.GIB))
    group(tmp_path / "system.slice/fdmr-compute@1.service", 8 * budget.GIB, 1, 1)
    with pytest.raises(ValueError, match="escaped"):
        budget.application_check(tmp_path)


def test_cache_reclaim_is_bay_only_non_swapping_and_requires_margin(monkeypatch, tmp_path):
    monkeypatch.setattr(budget, "CGROUP", tmp_path)
    before = {"memory.current": str(38 * budget.GIB), "memory.stat": "anon 1000000\nkernel 1000000",
              "memory.events": "oom 0\noom_kill 0"}
    after = {**before, "memory.current": str(31 * budget.GIB)}
    values = iter([before, after])
    monkeypatch.setattr(budget, "cgroup_state", lambda _: next(values))
    calls = []
    monkeypatch.setattr(budget, "run", lambda args, **kwargs: calls.append((args, kwargs)))
    result = budget.reclaim_bay_cache()
    assert result["after_bytes"] == 31 * budget.GIB
    args, options = calls[0]
    assert args[-2] == str(tmp_path / "100/memory.reclaim")
    assert args[-1].endswith(" swappiness=0") and options["timeout"] == 30
    values = iter([before, {**after, "memory.current": str(33 * budget.GIB)}])
    with pytest.raises(ValueError, match="did not establish"):
        budget.reclaim_bay_cache()


def test_readback_checks_effective_limits_and_unchanged_cfd():
    original = state()
    after = after_state(original)
    budget.verify_after(original, after)
    after["bay_cgroup"]["cpu.weight"] = "100"
    with pytest.raises(ValueError, match="effective cgroup"):
        budget.verify_after(original, after)
    after = after_state(original)
    after["cfd_cgroup"]["cpu.max"] = "1200000 100000"
    with pytest.raises(ValueError, match="CFD effective"):
        budget.verify_after(original, after)
    after = after_state(original)
    after["guests"]["lxc/100"]["values"]["net0"] = "unexpected network change"
    with pytest.raises(ValueError, match="non-resource configuration"):
        budget.verify_after(original, after)


def fixture_execution(monkeypatch):
    original = state()
    monkeypatch.setattr(budget, "snapshot", lambda: deepcopy(original))
    monkeypatch.setattr(budget, "application_check", lambda: {"checked": True})
    monkeypatch.setattr(budget, "reclaim_bay_cache", lambda: {"needed": False})
    calls = []
    monkeypatch.setattr(budget, "run", lambda args, **kwargs: calls.append(args))
    return original, calls


def test_dry_run_never_reclaims_sets_limits_or_calls_network_guard(monkeypatch, tmp_path):
    _, calls = fixture_execution(monkeypatch)
    def forbidden(*args):
        pytest.fail("dry-run attempted mutation or main API")
    monkeypatch.setattr(budget, "reclaim_bay_cache", forbidden)
    result = budget.execute(False, None, tmp_path, forbidden)
    assert result["status"] == "dry-run-passed" and not calls
    assert (tmp_path / "lxc-101.conf").read_text() == "cfd original"


def test_apply_only_sets_bay_after_backups_and_guards(monkeypatch, tmp_path):
    original, calls = fixture_execution(monkeypatch)
    states = iter([original, original, original, after_state(original)])
    monkeypatch.setattr(budget, "snapshot", lambda: deepcopy(next(states)))
    def apply(args, **kwargs):
        assert (tmp_path / "receipt.json").is_file()
        assert (tmp_path / "lxc-101.conf").read_text() == "cfd original"
        calls.append(args)
    monkeypatch.setattr(budget, "run", apply)
    result = budget.execute(True, "a" * 40, tmp_path, lambda *args: {"verified": True})
    assert result["status"] == "applied-and-verified"
    assert calls == [["pct", "set", "100", "--cores", "32", "--cpulimit", "10", "--cpuunits", "25", "--memory", "36864"]]


def test_failed_reclaim_or_concurrent_guest_change_never_sets_limits(monkeypatch, tmp_path):
    original, calls = fixture_execution(monkeypatch)
    def fail():
        raise ValueError("reclaim failed")
    monkeypatch.setattr(budget, "reclaim_bay_cache", fail)
    with pytest.raises(ValueError, match="reclaim failed"):
        budget.execute(True, "a" * 40, tmp_path, lambda *args: {})
    assert not calls
    assert json.loads((tmp_path / "receipt.json").read_text())["status"] == "failed"
    changed = deepcopy(original)
    changed["guests"]["lxc/101"]["raw"] = "concurrent edit"
    with pytest.raises(ValueError, match="concurrently"):
        budget.same_guests(original, changed)


def test_main_guard_denial_precedes_every_resource_write(monkeypatch, tmp_path):
    _, calls = fixture_execution(monkeypatch)
    def fail(*args):
        raise ValueError("not main")
    monkeypatch.setattr(budget, "reclaim_bay_cache", lambda: pytest.fail("guard denial reached reclaim"))
    with pytest.raises(ValueError, match="not main"):
        budget.execute(True, "a" * 40, tmp_path, fail)
    assert not calls
    assert "after_failure" in json.loads((tmp_path / "receipt.json").read_text())


def test_partial_pct_failure_saves_actual_state_without_unsafe_rollback(monkeypatch, tmp_path):
    original, calls = fixture_execution(monkeypatch)
    states = iter([original, original, original, after_state(original)])
    monkeypatch.setattr(budget, "snapshot", lambda: deepcopy(next(states)))
    def partial(args, **kwargs):
        calls.append(args)
        raise OSError("pct returned an error after changing limits")
    monkeypatch.setattr(budget, "run", partial)
    with pytest.raises(OSError, match="pct returned"):
        budget.execute(True, "a" * 40, tmp_path, lambda *args: {})
    record = json.loads((tmp_path / "receipt.json").read_text())
    assert record["status"] == "failed" and len(calls) == 1
    assert record["after_failure"]["bay_cgroup"]["memory.max"] == str(36 * budget.GIB)
    assert record["attempted_command"][:3] == ["pct", "set", "100"]

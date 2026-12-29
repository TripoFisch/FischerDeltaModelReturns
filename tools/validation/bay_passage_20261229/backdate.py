"""Isolate the first backward move of a parcel entering the mesh from a network."""

import numpy as np

from clock_order import parse, source
from mouth_grid import LAB, array, digest, freeze, read, save
from regional import provided
from scratch import execute, rewrite, sandbox, validate
from timing import check_motion
from timing import source as driver


def modify(tmp):
    root = tmp / "crates/fdmr-compute/src"
    assert tmp.resolve().parent == LAB.resolve()
    region = root / "region.rs"
    mesh = root / "mesh/mod.rs"
    r = region.read_text()
    u = mesh.read_text()
    # Only network-to-mesh handoffs in the backward sweep are in scope.
    call = "self.receive_from_network(i, h.via, h.t, h.mass, &h.weathering, h.bound);"
    assert r.count(call) == 2
    r = r.replace(call, call[:-2] + ", false);", 1)
    r = r.replace(call, call[:-2] + ", true);", 1)
    old = """        hl: &Weathering,
        bound: bool,
    ) {
        if let Via::Outlet(k) = via"""
    r = rewrite(
        r, old, old.replace("bound: bool,", "bound: bool,\n        back: bool,")
    )
    before = """        let taken = self.meshes[c.mesh]
            .tracer
            .borrow_mut()
            .take_parcel(c.x, c.y, mass, t, *hl);"""
    after = """        let mut receiver = self.meshes[c.mesh].tracer.borrow_mut();
        let taken = if back {
            receiver.take_back_from_network(c.x, c.y, mass, t, *hl)
        } else {
            receiver.take_parcel(c.x, c.y, mass, t, *hl)
        };"""
    r = rewrite(r, before, after)
    field = "    first_ashore: Option<(f64, f64, f64)>,"
    u = rewrite(u, field, field + "\n    back_at: Option<f64>,")
    u = rewrite(u, "first_ashore: None,", "first_ashore: None, back_at: None,", 2)
    method = """    pub(crate) fn take_back_from_network(
        &mut self, x: f64, y: f64, mass: f64, t: f64, hl: Weathering,
    ) -> bool {
        if !self.take_parcel(x, y, mass, t, hl) { return false; }
        self.parcels.last_mut().unwrap().back_at = Some(t);
        true
    }

"""
    token = "    /// Parcels that crossed a handoff edge since the last call, with their mass."
    u = rewrite(u, token, method + token)
    old = """    pub fn step_back_to(&mut self, t: f64) {
        while self.time > t {
            let dt = (self.time - t).min(MAX_DT);"""
    # A split at a handoff event keeps velocity sampling and displacement
    # on the same side of that event for each parcel.
    u = rewrite(
        u,
        old,
        old
        + """
            let dt = self.parcels.iter().filter_map(|p| p.back_at)
                .map(|entry| self.time - entry)
                .filter(|wait| *wait > 1.0e-9)
                .fold(dt, f64::min);
""",
    )
    token = """                let here = match p.view {
                    View::Surface => surface.as_ref().unwrap_or(&now),"""
    mark = u.index("    pub fn step_back_to")
    back = u[mark:]
    back = rewrite(
        back,
        token,
        """                if p.back_at.is_some_and(|entry| self.time > entry + 1.0e-9) {
                    continue;
                }
"""
        + token,
    )
    key = """                    born,
                    left,
                    ..p"""
    back = rewrite(
        back, key, key.replace("..p", "back_at: None,\n                    ..p")
    )
    u = u[:mark] + back
    region.write_text(r)
    mesh.write_text(u)
    return {"region": digest(region), "mesh": digest(mesh)}


def compare(before, after, meta, z):
    assert before.keys() == after.keys()
    outcome = {}
    for label, old in before.items():
        row = after[label]
        k = label.split("/")[0]
        fixed = (
            "received",
            "bay",
            "expected",
            "entered",
            "event",
            "sample",
            "mass_error",
            "destination",
            "ok",
        )
        invariant = all(row[x] == old[x] for x in fixed)
        same = row == old
        delta = float(np.linalg.norm(np.subtract(row["position"], old["position"])))
        item = {
            "preserved": invariant,
            "unchanged": same,
            "metres_changed": delta,
            "ok": row["ok"],
        }
        outcome[label] = item
        if row["turn"]:
            continue
        for key, s in (("old", old), ("patch", row)):
            audit = check_motion(
                meta,
                z,
                k,
                s["expected"],
                np.array(s["position"]),
                s["sample"],
                s["event"],
            )
            route = meta["routes"][k]
            areas = [p["stored"]["section"] for p in route["ends"]]
            destination = next(p for p in route["ends"] if p["index"] == s["expected"])
            rate = 0.25 * min(areas) / destination["stored"]["section"]
            audit["position_error_m"] = float(
                np.hypot(audit["solver_delta_s"] * rate, audit["off_normal_m"])
            )
            item[key] = audit
    return outcome


def summarize(before, tests):
    result = {}
    for dt in (300.0, 60.0, 30.0, 15.0, 5.0, -300.0):
        selected = {k: r for k, r in before.items() if r["dt"] == dt}
        group = {k: tests[k] for k in selected}
        back = [group[k] for k, r in selected.items() if r["back"]]
        reverse = [t for t in back if "old" in t]
        summary = {
            "cases": len(group),
            "flow_intact": sum(t["preserved"] for t in group.values()),
            "same_forward": sum(
                group[k]["unchanged"] for k, r in selected.items() if not r["back"]
            ),
            "ok": sum(t["ok"] for t in group.values()),
            "reverse_steady": len(reverse),
            "positions_moved": sum(t["metres_changed"] > 1.0e-9 for t in back),
            "largest_movement_m": max(t["metres_changed"] for t in back),
        }
        for k in ("old", "patch"):
            summary[k] = {
                "max_steady_error_m": max(t[k]["position_error_m"] for t in reverse),
                "consistent": sum(t[k]["consistent"] for t in reverse),
            }
        result[str(int(dt))] = summary
        print(
            int(dt),
            summary["flow_intact"],
            summary["same_forward"],
            summary["old"],
            summary["patch"],
        )
    return result


def main():
    identity = freeze("backdate")
    original = source()
    expected = parse(original)
    meta = read("interfaces")["meshes"]["original"]
    z = array("interface_original", meta["private"])
    inputs, _ = provided(meta)
    with sandbox(driver()) as tmp:
        baseline = execute(tmp, inputs)
        assert baseline == original
        changes = modify(tmp)
        trial = execute(tmp, inputs)
        tests = validate(tmp)
    p = LAB / "backward.tsv"
    with p.open("x") as f:
        f.write(trial)
    outcomes = compare(expected, parse(trial), meta, z)
    totals = summarize(expected, outcomes)
    save(
        "backdate",
        {
            "identity": identity,
            "baseline_exact": True,
            "source": changes,
            "regression": tests,
            "private": digest(p),
            "summary": totals,
            "cases": outcomes,
        },
    )
    print(tests)


if __name__ == "__main__":
    main()

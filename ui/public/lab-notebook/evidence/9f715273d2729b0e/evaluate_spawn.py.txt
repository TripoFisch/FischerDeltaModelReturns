"""Select on 2023, then run the fixed candidates without access to verification targets."""

import numpy as np

from hour_spawn import HOURLY, compare, profiles
from memory_spawn import HYSTERESIS, MEMORY, OUTLET, estimates
from predict_spawn import COMB, CONTROLS, MIX, POLICY, RIFFLE, WEATHER, predict
from prepare_spawn import DAY, FEA, GROUPS, LEAD, RIF, SAC, SITES, sample
from score_spawn import MANAGED, SCREENS, expose, pick, score
from spawn_inputs import CACHE, read, save

ALL = tuple(range(9))
SIX = (1, 2, 3, 4, 6, 7)
COMMON = ("process", *COMB, *MEMORY, *HYSTERESIS, *OUTLET)
FAMILIES = {"sacramento": POLICY, "feather": MIX, "riffle": RIFFLE}


def extra_codes(choice):
    return [
        "process",
        choice["blend"],
        choice["memory"],
        choice["hysteresis"],
        choice["outlet"],
    ]


def predict_all(x, c, choice, local):
    t, f = predict(x, c, choice, local)
    t = estimates(x, t, c, choice["memory"])
    modes = profiles(x, t, f)
    offset = modes[choice["profile"]] - modes["flat"]
    combinations = {"cycle_" + k: t[k][..., None] + offset for k in extra_codes(choice)}
    modes.update(combinations)
    return t, f, modes


def select(local=True):
    x, obs = sample(2023, local=local)
    y = obs["temp"]
    choice = {}
    loss = {}

    def use(family, t, sites, names, mask=None):
        p, q = t, y
        if mask is not None:
            p = {k: z[mask] for k, z in t.items()}
            q = y[mask]
        choice[family], loss[family] = pick(p, q, sites, names)

    t, f = predict(x, "main")
    use("policy", t, SAC, POLICY)
    use("riffle", t, RIF, RIFFLE)
    choice["mixing"] = MIX[0]
    t, f = predict(x, "main", choice)
    use("mixing", t, FEA, MIX)
    t, f = predict(x, "main", choice, local)
    use("blend", t, ALL, COMB)
    estimates(x, t, "main")
    use("memory", t, ALL, MEMORY)
    estimates(x, t, "main", choice["memory"])
    use("hysteresis", t, ALL, HYSTERESIS)
    use("outlet", t, ALL, OUTLET)
    if local:
        use("weather", t, ALL, WEATHER, x["spatial"])
        assert x["spatial"].sum() == 3
    modes = profiles(x, t, f)

    def hourly(group, source, names):
        s = compare(source, obs["hourly"], ALL)
        z = {k: s[k]["error"]["rmse"] for k in names}
        choice[group] = min(z, key=z.get)
        loss[group] = z

    hourly("profile", modes, HOURLY[3:])
    _, _, modes = predict_all(x, "main", choice, local)
    hourly("hybrid", modes, ["cycle_" + k for k in extra_codes(choice)])
    return {"selected": choice, "loss": loss}


def support(x, obs):
    result = {}
    t = x["time"]
    for key, raw, goal, eligible in (
        ("water", SITES, "temp", "ready"),
        ("flow", ("KWK20", "BND20", "THA85", "GRL20"), "flow", "ready_flow"),
    ):
        panel = result[key] = {}
        for j, s in enumerate(raw):
            valid = np.isfinite(obs[goal][:, j]) & obs[eligible][:, [j]]
            seen = np.unique((t[:, None] + LEAD * DAY)[valid])
            n = 0
            prev = 0
            for i in range(len(t)):
                if valid[i].all() and (not n or t[i] >= prev + 14 * DAY):
                    n += 1
                    prev = t[i]
            panel[s] = {
                "launches": len(t),
                "possible": int(valid.size),
                "matched": int(valid.sum()),
                "days": len(seen),
                "eligible": int(obs[eligible][:, j].sum()),
                "complete": int(valid.all(-1).sum()),
                "nonoverlap": n,
                "last": int(valid[:, -1].sum()),
            }
    return result


def coupled(t, f, obs, c):
    z = {}
    ct = read("riffle-fits")["main"]
    for pos, (th, q) in enumerate(((3, 1), (7, 3))):
        groups = {}
        for key, cut in zip(("q10", "q25", "q50"), ct["quantiles"], strict=True):
            item = groups[key] = {"threshold": cut[pos]}
            for name, tk, qk in (
                [(k, k, k) for k in CONTROLS]
                + [("temp_only", "prior", "hold"), ("flow_only", "hold", "prior")]
                + [(k, k, "prior") for k in extra_codes(c)]
            ):
                item[name] = expose(
                    t[tk][:, th],
                    obs["temp"][:, th],
                    extra=(f[qk][:, q], obs["flow"][:, q], cut[pos]),
                    full=True,
                )
        z[SITES[th]] = groups
    return z


def screens(t, obs, x, c):
    import datetime

    z = {}
    names = (*CONTROLS, *extra_codes(c))
    for panel, sites in {**GROUPS, "downstream": SIX}.items():
        z[panel] = {
            k: {
                name: expose(t[name][:, sites], obs["temp"][:, sites], *lim, full=True)
                for name in names
            }
            for k, lim in SCREENS.items()
        }
    for managed, (site, threshold) in MANAGED.items():
        truth = obs["temp"][:, site].copy()
        if managed == "robinson":
            # Count days beginning June 1 or later at 08 UTC.
            y = datetime.datetime.fromtimestamp(int(x["time"][0]), datetime.UTC).year
            from source_hours import stamp

            truth[x["time"][:, None] + (LEAD - 1) * DAY < stamp(str(y) + "-06-01")] = (
                np.nan
            )
        z[managed] = {
            name: expose(t[name][:, site], truth, threshold, full=True)
            for name in (
                *names,
                *FAMILIES["riffle" if managed == "robinson" else "sacramento"],
            )
        }
    return z


def spatial(x, t, obs):
    mask = x["spatial"]
    assert mask.sum() == 3
    tables = {}
    reduced = {k: v[mask] for k, v in t.items()}
    names = (*CONTROLS, "process", *WEATHER, *("process_" + v for v in WEATHER))
    for key, g in {**GROUPS, "all": ALL}.items():
        tables[key] = score(reduced, obs["temp"][mask], g, names, CONTROLS)
    return tables


def run(y, c, local=True):
    x, obs = sample(y, local=local)
    t, f, h = predict_all(x, "main", c, local)
    q = str(y)
    save("support-" + q, support(x, obs))
    tables = {}
    for key, g in {**GROUPS, "pooled": ALL}.items():
        names = (*CONTROLS, *FAMILIES.get(key, ()), *COMMON)
        tables[key] = score(t, obs["temp"], g, names, CONTROLS)
    save("point-" + q, tables)
    save("joint-" + q, coupled(t, f, obs, c))
    save("exposure-" + q, screens(t, obs, x, c))
    if local:
        save("weather-" + q, spatial(x, t, obs))
    hourly = {
        key: compare(h, obs["hourly"], g)
        for key, g in {**GROUPS, "pooled": ALL}.items()
    }
    save("hourly-" + q, hourly)
    details = {}
    for group, sites in GROUPS.items():
        details[group] = {}
        active = {k: h[k] for k in HOURLY[:3] + (c["profile"], c["hybrid"])}
        for name, lim in SCREENS.items():
            details[group][name] = compare(active, obs["hourly"], sites, *lim)
    save("hourly-conditions-" + q, details)
    data = {
        **{"t_" + k: v for k, v in t.items()},
        **{"flow_" + k: v for k, v in f.items()},
        **{"hour_" + k: v for k, v in h.items()},
        **obs,
        "time": x["time"],
    }
    np.savez_compressed(CACHE / ("paths-" + q + ".npz"), **data)
    panel = tables["pooled"]
    for method in (*CONTROLS, *extra_codes(c)):
        v = panel[method]
        a = v["warm"]["day"]
        print(
            q,
            method,
            *(round(v["point"][p]["rmse"], 3) for p in ("all", "week2", "day14")),
            a["n"],
            a["miss"],
            a["false"],
        )


if __name__ == "__main__":
    import sys

    if sys.argv[1:] == ["development"]:
        z = select()
        save("choice", z)
        run(2023, z["selected"])
    elif sys.argv[1:] == ["challenge"]:
        from freeze_spawn import verify

        verify()
        for y in (2024, 2026):
            run(y, read("choice")["selected"])
    else:
        raise ValueError("Specify development or challenge")

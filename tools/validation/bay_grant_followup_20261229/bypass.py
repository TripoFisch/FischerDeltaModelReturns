"""Nested alternative for periods when the Delta-Mendota meter is absent."""

import argparse
import json
from unittest.mock import patch

import numpy as np

from grant_inputs import HERE, SITES, WINDOWS, digest, grid, readings
from grant_run import receipt, save
from intake import NEW, last_two_weeks, lead, pulse, score


def reduce(raw, mode, step, delay=0):
    # Reuse the same feature builder, replacing the DMC column with the
    # explicitly named Middle River column. Never impute DMC observations.
    proxy = raw | {"odm": raw["middle"]}
    if mode == "now":
        m, y = pulse(proxy, delay, step, False)
        return {
            "lag": m["lag"],
            "middle": m["inlet"],
            "byron": m["north"],
            "surge": m["surge"],
        }, y
    m, y = lead(proxy, step)
    x = m["near"]
    # Intercept plus four fields each for Grant, Bacon, Middle and Byron.
    assert x.shape[1] == 17
    return {
        "hold": m["hold"],
        "local": m["local"],
        "bacon_byron": np.c_[x[:, :9], x[:, 13:]],
        "bacon_middle": x[:, :13],
        "three": x,
    }, y


def evaluate():
    prior = json.loads((HERE / "responses.json").read_text())
    result = {}
    for y, months in WINDOWS.items():
        raw = readings(y)
        for m in months:
            if m in (6, 8):
                continue
            tag = f"{y}-{m:02d}"
            settings = prior[tag]["old-+0"].get("settings")
            if settings is None:
                continue
            q = grid(raw, y, m)
            q["time"] = 0.25 * np.arange(len(q["grant"]))
            b = last_two_weeks(q)
            part = {}
            for step in (0, -1, 1):
                rows = [reduce(v, "now", step, settings[-1]) for v in b]
                part[f"now-{step:+d}"] = score(rows, list(rows[0][0]), ["lag"])
            for horizon in (1, 4):
                for embargo in (1, 0, 4):
                    rows = [reduce(v, "future", horizon + embargo) for v in b]
                    key = f"{15 * horizon}min-{15 * embargo}min"
                    part[key] = score(rows, list(rows[0][0]), ["hold", "local"])
            assert part["15min-60min"] == part["60min-15min"]
            result[tag] = part
    save("bypass", result)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=["lock", "evaluate", "verify"])
    action = p.parse_args().action
    with patch.dict(SITES, {"byron": NEW["byron"]}):
        data = receipt()
        for name in ("intake.py", "bypass.py", "responses.json", "intake-seal.json"):
            data["files"][name] = digest(HERE / name)
        data["plans"]["bypass-plan.md"] = (
            "5de68bd14a0bf7a56b7bfa96dc4ff3fc3bcadfa940048a248f55d42a2de25329"
        )
        if action == "lock":
            assert not (HERE / "bypass.json").exists()
            save("bypass-protocol", data)
            return
        assert data == json.loads((HERE / "bypass-protocol.json").read_text())
        evaluate()
        meta = {
            "bypass": digest(HERE / "bypass.json"),
            "inputs": digest(HERE / "bypass-protocol.json"),
        }
        if action == "verify":
            assert meta == json.loads((HERE / "bypass-seal.json").read_text())
        else:
            save("bypass-seal", meta)


if __name__ == "__main__":
    main()

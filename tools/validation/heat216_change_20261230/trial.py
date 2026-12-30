"""Evaluate forecasts with historical observations withheld from candidate functions."""

from dataclasses import dataclass

import numpy as np
from tidalreach import metrics


@dataclass(frozen=True)
class Forecast:
    reading: np.ndarray
    water: np.ndarray


class Experiment:
    def __init__(self, name, modes, simulate):
        self.name = name
        self.modes = tuple(modes)
        self.simulate = simulate

    def compute(self, scenarios, controls, idx, y, lead):
        candidates = self.simulate(scenarios)
        assert tuple(candidates) == self.modes
        predictions = controls.copy()
        for name, record in candidates.items():
            assert name not in predictions
            predictions[name] = record.reading
            predictions[name + "_water"] = record.water
        fields = np.array(list(predictions.values()))
        assert np.isfinite(fields).all() and fields.min() >= -2 and fields.max() <= 45
        scores = metrics(y, lead, fields[:, idx])
        if "methods" not in self.evidence:
            self.evidence["methods"] = list(predictions)
            self.evidence["candidates"] = list(self.modes)
        assert self.evidence["methods"] == list(predictions)
        row = {
            key: [r["n"], *r["rmse"]] if r else None
            for key, r in scores.items()
            if key != "hour_one"
        }
        for k in ("all", "changes"):
            for s in ("mae", "bias"):
                row[k + "_" + s] = [scores[k]["n"], *scores[k][s]]
        return row

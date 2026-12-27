"""Keep thermometer inputs separate from survey outcomes and preserve the sample comparison."""

from copy import deepcopy
from datetime import date
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "tools/validation/harbor_encounters_20261227"


@pytest.fixture
def study(monkeypatch):
    monkeypatch.syspath_prepend(str(HERE))
    import forecast_region
    import score_interviews
    import interview_mix

    return forecast_region, score_interviews, interview_mix


def test_held_and_predicted_use_same_samples(study):
    source, scores, _ = study
    evidence = source.read(HERE / "coverage.json")
    data = source.read(HERE / "scores.json")
    assert scores.evaluate({"qualified": False}, []) == {"unscored": True}
    assert scores.decision(data["studies"], evidence) == data["comparison"]
    assert not data["comparison"]["passed"]
    predicted = data["studies"]["forecast"]["delays"]["2"]
    held = data["studies"]["held"]["delays"]["2"]
    assert predicted["overall"]["all"]["observed"] == 407
    assert predicted["overall"]["all"]["trips"] == 944
    invalid = deepcopy(held)
    invalid["leads"]["1"]["all"]["dates"] += 1
    with pytest.raises(AssertionError):
        scores.compare(predicted, invalid)


def test_interviews_mixed_releases_and_kept(study):
    _, _, mix = study
    days = [date(2022, 6, i) for i in (1, 1, 2)]
    values = [dict(trips=1, hours=2, released=3, positive=1, kept_trips=1),
              dict(trips=1, hours=2, released=2, positive=1, kept_trips=0),
              dict(trips=1, hours=2, released=0, positive=0, kept_trips=0)]
    group = mix.cell(list(zip(days, ["34"] * 3, values)))
    assert group["counts"]["released_only"] == 1 and group["counts"]["kept"] == 1
    assert group["trip"]["any_bass"] == 2/3
    assert group["date"]["any_bass"] == .5 and not group["eligible"]


def test_common_weights_and_unknown_catches(study):
    source, _, mix = study
    results = source.read(HERE / "mix.json")
    assert mix.checks(results["baseline"], results["matched"]) == results["decision"]
    assert results["decision"]["descriptive_support"] and results["decision"]["expanded_overlap"]
    for g in results["matched"].values():
        assert g["coverage"] and sum(g["weights"].values()) == pytest.approx(1.)
        for label, n in g["kept"].items():
            assert n == sum(block[label]["counts"]["trips"] for block in g["groups"].values())
            for metric in ("trip", "date"):
                for kind in mix.KINDS:
                    avg = sum(g["weights"][k] * c[label][metric][kind] for k, c in g["groups"].items())
                    assert avg == pytest.approx(g[metric]["shares"][label][kind])


def test_unsupported_grouping_cannot_pass(study):
    source, _, mix = study
    results = source.read(HERE / "mix.json")
    results["matched"]["month_state_hours"]["coverage"] = False
    assert not mix.checks(results["baseline"], results["matched"])["descriptive_support"]

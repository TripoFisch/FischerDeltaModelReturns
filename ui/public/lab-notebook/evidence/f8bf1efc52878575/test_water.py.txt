from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify as v  # noqa: E402


def test_no_early_scoring():
    with pytest.raises(ValueError, match="Outside"):
        v.run(Path("."), Path("absent"), v.seal.START-1)


def test_exact_clock_and_full_day_support():
    track = [{"t": v.seal.PUB+i*v.seal.DAY, "issued": 10, "hold": 9,
              "earlierLocal": 13} for i in range(1, 15)]
    field = dict(site="SCQC1", quantity="water_temperature", forecasts=track)
    obs = {r["t"]: 13 for r in track}
    end = v.seal.STOP + v.seal.DAY
    result = v.report(field, obs, end, False)
    assert result["coverageEligible"] and result["later"]["observed"] == 12
    assert result["later"]["misses"] == {"issued": 12, "hold": 12, "earlierLocal": 0}
    assert not v.report(field, obs, end-1, False)["coverageEligible"]
    k = track[7]["t"]
    obs[k+1] = obs.pop(k)
    assert not v.report(field, obs, end, False)["coverageEligible"]
    field["forecasts"] = track + [track[-1]]
    with pytest.raises(ValueError, match="clock"):
        v.report(field, obs, end, False)


def test_bad_seal(tmp_path):
    (tmp_path/"receipt.json").write_text('{"sha256": "bad"}')
    (tmp_path/"forecasts.json").write_text("{}")
    with pytest.raises(ValueError, match="mismatch"):
        v.load(tmp_path, "primary")

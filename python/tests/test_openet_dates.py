"""Separate a retained observation date from a failed or delayed poll."""
from types import SimpleNamespace
from urllib.error import HTTPError

import pytest

from fdmr_adapters import openet
from fdmr_runner import openet_poll
from fdmr_store import Store, Value

DAY = 86400
NOW = 20817 * DAY
AREA = {"site": "fixture", "box": [0, 0, .01, .01]}


@pytest.mark.parametrize("kept", [None, 1, 13, 61])
@pytest.mark.parametrize("error", ["404", "empty", "disconnect"])
def test_sampler_keeps_only_known_completed_dates(monkeypatch, kept, error):
    store = Store()
    days = [0, -1] + ([] if kept is None else [kept])
    store.put_values(openet.SOURCE, AREA["site"], openet.PARAMETER, "mm",
                     [Value(NOW - d * DAY, 1.) for d in days])
    run = SimpleNamespace(store=store, now=NOW + 1200)

    def fail(*args, **kwargs):
        if error == "404":
            raise HTTPError(openet.URL, 404, "fixture", {}, None)
        if error == "empty":
            raise openet.NoReadings("fixture")
        raise OSError("fixture")

    monkeypatch.setattr(openet, "OpenEtAdapter", lambda _: SimpleNamespace(fetch=fail))
    status = {}
    with pytest.raises((HTTPError, openet.NoReadings, OSError)):
        openet_poll._sample(run, AREA, NOW - 60 * DAY, NOW - 8 * DAY, status)
    assert status["latest_day"] == (NOW - kept * DAY if kept and kept <= 60 else None)
    assert status["result"] == {"404": "http-404", "empty": "empty", "disconnect": "failed"}[error]
    store.close()

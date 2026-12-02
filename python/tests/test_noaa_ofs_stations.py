"""NOAA's forecast models at their own stations (#194): each cycle's nowcast
station file read for the named points, stored by `<ofs>:<name>`, and
scored beside our network at its check stations."""

from datetime import datetime, timezone

import h5py
import numpy as np
import pytest

from fdmr_adapters import noaa_ofs_stations as ofs
from fdmr_runner import network_run
from fdmr_store import Store, Value

H = 3600
DAY = 86_400
T0 = int(datetime(2026, 11, 30, tzinfo=timezone.utc).timestamp())


def test_a_cycles_station_file_is_named_as_noaa_names_it():
    url = ofs.stations_url("sscofs", T0 + 3 * H)
    assert url == ("https://noaa-nos-ofs-pds.s3.amazonaws.com/sscofs/netcdf/2026/11/30/"
                   "sscofs.t03z.20261130.stations.nowcast.nc")


def test_the_cycles_asked_are_those_whose_nowcasts_cover_the_window():
    hours = [3, 9, 15, 21]
    # From midnight to 10:00: the 03 cycle (21-03) and the 09 (03-09); the 15 covers 09-15, so it too.
    assert ofs.cycles_between(T0, T0 + 10 * H, hours) == [T0 + 3 * H, T0 + 9 * H, T0 + 15 * H]
    # From just after the 09 cycle's last hour: the next one only.
    assert ofs.cycles_between(T0 + 9 * H + 1, T0 + 11 * H, hours) == [T0 + 15 * H]
    # Across midnight.
    assert ofs.cycles_between(T0 + 22 * H, T0 + DAY + 4 * H, hours) == [T0 + DAY + 3 * H, T0 + DAY + 9 * H]


def test_time_units_are_read_as_the_file_states_them():
    per, epoch = ofs.epoch_of("seconds since 2018-01-01 00:00:00")
    assert per == 1.0 and epoch == datetime(2018, 1, 1, tzinfo=timezone.utc).timestamp()
    assert ofs.epoch_of("days since 2000-01-01")[0] == 86_400.0
    with pytest.raises(ValueError):
        ofs.epoch_of("fortnights since 2000-01-01")


def _station_file(path, t0, names, z):
    with h5py.File(path, "w") as f:
        f["time"] = (np.arange(z.shape[0]) * 360.0 + t0 - datetime(2018, 1, 1, tzinfo=timezone.utc).timestamp())
        f["time"].attrs["units"] = b"seconds since 2018-01-01 00:00:00"
        f["name_station"] = np.array([[bytes([c]) for c in n.ljust(20).encode()] for n in names], dtype="S1")
        f["zeta"] = z.astype("f4")


def test_the_named_stations_are_read_from_one_file(tmp_path):
    p = tmp_path / "st.nc"
    z = np.arange(61 * 4, dtype=float).reshape(61, 4) / 100
    _station_file(p, T0 - 3 * H, ["cpdp", "asto", "skam", "temc"], z)
    t, got = ofs.read("any", ["temc", "asto"], get=lambda url: p.read_bytes())
    assert t[0] == T0 - 3 * H and t[-1] == T0 + 3 * H
    assert np.allclose(got["asto"], z[:, 1]) and np.allclose(got["temc"], z[:, 3])
    with pytest.raises(KeyError, match="dick"):
        ofs.read("any", ["dick"], get=lambda url: p.read_bytes())


def test_levels_are_stored_by_model_and_station_and_a_missing_cycle_passed_over():
    asked = []

    def read(url, names):
        asked.append(url)
        if ".t09z." in url:
            raise FileNotFoundError(url)  # not posted yet
        c = int(datetime.strptime(url.split(".")[-4], "%Y%m%d").replace(tzinfo=timezone.utc).timestamp()) \
            + int(url.split(".t")[1][:2]) * H
        t = np.arange(c - 6 * H, c + 1, 360)
        return t, {n: np.full(len(t), 1.5) for n in names}

    store = Store()
    n = ofs.OfsStationsAdapter(store, read).fetch("sscofs", ["asto", "skam"], [3, 9], T0, T0 + 8 * H)
    assert len(asked) == 2 and n == 2 * 61
    v = store.values(ofs.SOURCE, "sscofs:asto", "water_level", 0, 2**62)
    assert v[0].t == T0 - 3 * H and v[-1].t == T0 + 3 * H and v[0].value == 1.5


def test_another_model_is_scored_beside_ours_on_the_same_readings():
    store = Store()
    tm = np.arange(T0, T0 + 3 * DAY, 360, dtype=float)
    tide = np.sin(2 * np.pi * tm / 44_712.0)  # M2
    measured = 1.2 + tide
    ours = 1.25 + 0.5 * tide  # half the range, on the same datum
    theirs = 0.2 + tide  # the full range, on a datum 1 m higher than the readings'
    store.put_values(ofs.SOURCE, "sscofs:asto", "water_level", "m",
                     [Value(int(t), float(z), None) for t, z in zip(tm, theirs) if t < T0 + 2 * DAY])
    got = network_run.beside(store, {"name": "SSCOFS", "source": ofs.SOURCE, "site": "sscofs:asto"},
                             tm, measured, ours, int(tm[0]), int(tm[-1]))
    assert got["readings"] == 2 * 240  # only where its series reaches
    assert got["rmse_tide_m"] == pytest.approx(0.0, abs=1e-3)
    assert got["ours_rmse_tide_m"] == pytest.approx(0.5 / np.sqrt(2), abs=0.01)
    assert got["range_ratio"] == pytest.approx(1.0, abs=0.01)
    assert got["offset_m"] == pytest.approx(-1.0, abs=0.01)
    # Nothing to score where it has nothing.
    assert network_run.beside(store, {"name": "X", "source": ofs.SOURCE, "site": "sscofs:none"},
                              tm, measured, ours, int(tm[0]), int(tm[-1])) is None

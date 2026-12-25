"""Our own advection-dispersion block (fdmr_plugins.transport, #124), on the
standard problems: water of one concentration stays so, mass is kept,
a front travels at the water's speed without overshoot, a pulse spreads as
its dispersion coefficient says, junctions mix by flow, pools are well mixed,
and a level boundary's inflow carries its concentration."""

import numpy as np
import pytest

from fdmr_plugins.transport import Network, Transport, Water


def line(n_channels=1, length=10_000.0, lam=0.0, cell=100.0, **kw):
    """Channels end to end, nodes 0, 1, ..., n."""
    return Network(n_channels + 1, list(range(n_channels)), list(range(1, n_channels + 1)), [length] * n_channels,
                   [lam] * n_channels, cell_length=cell, **kw)


def steady(net, q, area, dt, nodes_in=None, load=None, **kw):
    v = np.array([area * L for L in net.length])
    return Water(dt, v, np.tile([q, q], (len(net.length), 1)), node_inflow=nodes_in, node_load=load, **kw)


def test_one_concentration_stays_so():
    net = line(2, lam=100.0, cell=200.0)
    tr = Transport(net, np.full(2, 1000.0 * 10_000), conc=5.0)
    inflow = np.zeros(3)
    inflow[0], inflow[2] = 20.0, -20.0
    load = np.zeros(3)
    load[0] = 20.0 * 5.0
    rng = np.random.default_rng(3)
    for _ in range(50):
        q = 20.0 + rng.normal(0, 5)
        w = Water(300.0, np.full(2, 1000.0 * 10_000), np.array([[20.0, q], [q, 20.0]]), node_inflow=inflow, node_load=load)
        # The channels' water changes as their end flows say.
        w.volume = tr.v.reshape(2, -1).sum(axis=1) + 300.0 * np.array([20.0 - q, q - 20.0])
        tr.step(w)
    assert np.allclose(tr.c, 5.0) and np.allclose(tr.cn, 5.0)


def test_boundary_export_partition_tracks_reversals_without_changing_transport():
    net = line(boundary_nodes=[0, 1])
    volume = np.array([20.0 * 10_000])
    tracer = Transport(net, volume, conc=1.0, track_boundary_export=True)
    reference = Transport(net, volume, conc=1.0)
    start = tracer.mass()
    for q in (10., -10.):
        water = steady(net, q, 20., 60., boundary_conc=np.zeros(2))
        tracer.step(water)
        reference.step(water)
        assert tracer.boundary_export.sum() == pytest.approx(tracer.out)
        assert tracer.mass() + tracer.out == pytest.approx(start)
        assert np.array_equal(reference.c, tracer.c)
        if q > 0:
            assert tracer.boundary_export[0] == 0.
    assert np.all(tracer.boundary_export > 0.)
    assert reference.boundary_export is None


def test_mass_is_kept():
    net = line(1, lam=50.0)
    tr = Transport(net, np.array([1000.0 * 10_000]))
    tr.c[40:60] = 100.0
    m0 = tr.mass()
    for _ in range(100):  # the tide back and forth, nothing in or out at the ends
        tr.step(Water(300.0, np.array([1000.0 * 10_000]), np.array([[0.0, 0.0]])))
    assert tr.mass() == pytest.approx(m0, rel=1e-12)


def test_a_front_travels_at_the_waters_speed_without_overshoot():
    net = line(1, length=20_000.0, cell=100.0)
    area, q, dt = 500.0, 250.0, 60.0  # 0.5 m/s
    tr = Transport(net, np.array([area * 20_000.0]))
    inflow = np.array([q, -q])
    load = np.array([q * 1.0, 0.0])
    for _ in range(300):  # 5 hours: the front 9 km down
        tr.step(steady(net, q, area, dt, inflow, load))
    x = (np.arange(net.cells) + 0.5) * 100.0
    c = tr.channel_conc(0)
    assert c.max() <= 1.0 + 1e-9 and c.min() >= -1e-9
    half = x[np.argmin(np.abs(c - 0.5))]
    assert half == pytest.approx(9000.0, abs=300.0)
    width = x[np.argmin(np.abs(c - 0.1))] - x[np.argmin(np.abs(c - 0.9))]
    assert width < 1500.0  # limited advection keeps the front sharp: upwind alone spreads it about twice as far


def test_a_pulse_spreads_as_its_dispersion_says():
    # K = lambda |u|: lambda 200 m at 0.5 m/s is 100 m2/s; variance grows by 2 K t.
    net = line(1, length=40_000.0, lam=200.0, cell=100.0)
    area, q, dt = 500.0, 250.0, 60.0
    tr = Transport(net, np.array([area * 40_000.0]))
    x = (np.arange(net.cells) + 0.5) * 100.0
    tr.c = np.exp(-0.5 * ((x - 8000.0) / 500.0) ** 2)

    def moments():
        m = tr.c.sum()
        mu = (tr.c * x).sum() / m
        return m, mu, (tr.c * (x - mu) ** 2).sum() / m

    m0, mu0, var0 = moments()
    t = 600 * dt
    for _ in range(600):
        tr.step(steady(net, q, area, dt, np.array([q, -q]), np.zeros(2)))
    m1, mu1, var1 = moments()
    assert m1 == pytest.approx(m0, rel=1e-6)
    assert mu1 - mu0 == pytest.approx(0.5 * t, rel=0.02)
    k = (var1 - var0) / (2 * t)
    assert k == pytest.approx(100.0, rel=0.15)  # what the scheme itself adds is under 15% of it


def _pulse_through(n_channels: int, scheme: str, tide: bool) -> tuple[np.ndarray, np.ndarray]:
    """A pulse carried down 40 km of channel cut into n_channels end to end (200 m cells, no
    dispersion: the scheme's own spreading alone), with the tide back and forth if asked; the
    cells' concentrations."""
    length, area, dt = 40_000.0 / n_channels, 500.0, 60.0
    net = line(n_channels, length=length, cell=200.0)
    tr = Transport(net, np.full(n_channels, area * length), scheme=scheme)
    x = (np.arange(net.cells) + 0.5) * 200.0
    tr.c = np.exp(-0.5 * ((x - 10_000.0) / 600.0) ** 2)
    v = np.full(n_channels, area * length)
    for k in range(1200):  # 20 hours at a mean 0.28 m/s, with the tide 0.6 m/s either way about it
        q = 139.0 + (300.0 * np.sin(2 * np.pi * k * dt / 44_712.0) if tide else 0.0)
        inflow = np.zeros(n_channels + 1)
        inflow[0], inflow[-1] = q, -q
        tr.step(Water(dt, v, np.full((n_channels, 2), q), node_inflow=inflow, node_load=np.zeros(n_channels + 1)))
    return x, tr.c


@pytest.mark.parametrize("tide", [False, True])
def test_a_pulse_crosses_a_junction_as_if_it_were_not_there(tide):
    # A junction with one channel in and one out is a point on the channel: ten 4 km channels end to
    # end must carry a pulse as one 40 km channel does (#156). Limited within each channel only, and
    # upwind at its ends (the block as #124 built it), the pulse spread about a quarter wider and its
    # peak fell 15 to 18% lower, salt smeared at every junction.
    x, one = _pulse_through(1, "tvd-van-leer", tide)
    _, ten = _pulse_through(10, "tvd-van-leer", tide)
    assert np.abs(ten - one).max() < 1e-9 * one.max()
    _, inner = _pulse_through(10, "tvd-van-leer-inner", tide)

    def spread(c):
        mu = (c * x).sum() / c.sum()
        return np.sqrt((c * (x - mu) ** 2).sum() / c.sum())
    assert inner.max() < 0.9 * one.max() and spread(inner) > 1.15 * spread(one)


def test_a_junction_mixes_by_flow():
    # Two channels into node 2, one out: 30 m3/s at 10 and 10 m3/s at 50 make 20.
    net = Network(4, [0, 1, 2], [2, 2, 3], [2000.0] * 3, [0.0] * 3, cell_length=100.0)
    v = np.full(3, 100.0 * 2000.0)
    tr = Transport(net, v)
    inflow = np.array([30.0, 10.0, 0.0, -40.0])
    load = np.array([300.0, 500.0, 0.0, 0.0])
    for _ in range(1500):  # well past the slower channel's 20,000 s
        tr.step(Water(60.0, v, np.array([[30.0, 30.0], [10.0, 10.0], [40.0, 40.0]]), node_inflow=inflow, node_load=load))
    assert tr.cn[2] == pytest.approx(20.0, rel=1e-6) and tr.channel_conc(2)[-1] == pytest.approx(20.0, rel=1e-6)


def test_a_pool_is_well_mixed_and_a_level_boundary_brings_its_concentration():
    # Node 0 a level boundary at 30; water flows in from it, through the channel, into a pool off node 1.
    net = line(1, length=2000.0, cell=100.0, pools=1, openings=[(0, 1)], boundary_nodes=[0])
    v = np.array([100.0 * 2000.0])
    tr = Transport(net, v, pool_volume=np.array([1e6]))
    cb = np.array([30.0, 0.0])
    vp = 1e6
    for _ in range(600):
        vp += 60.0 * 10.0
        tr.step(Water(60.0, v, np.array([[10.0, 10.0]]), pool_volume=np.array([vp]), opening_flow=np.array([10.0]),
                      boundary_conc=cb))
    # In 36,000 s the pool has taken 0.36 hm3: the channel's first 0.2 hm3 at 0, then 0.16 hm3 at 30.
    expected = 30.0 * (600 * 600.0 - 2e5) / vp
    assert tr.cp[0] == pytest.approx(expected, rel=0.2)
    assert tr.mass() == pytest.approx(tr.inn - tr.out, rel=1e-9)


def test_an_unknown_scheme_is_refused():
    with pytest.raises(ValueError):
        Transport(line(), np.array([1.0]), scheme="spectral")


def test_a_land_unit_returns_the_salt_it_took_a_window_later():
    from fdmr_plugins.transport.land import WINDOW_S, SaltBalance

    dt = 3600.0
    law = SaltBalance(1, dt)
    steps = int(WINDOW_S // dt)
    # It takes 2 m3/s at 10 and returns 1 m3/s: given 1, the drain should carry 20.
    for _ in range(steps):
        c = law.conc(np.array([1.0]), np.array([2.0]), np.array([10.0]), np.array([1.0]))
    assert c[0] == 1.0  # the first window keeps the given salinity
    for _ in range(3):
        c = law.conc(np.array([1.0]), np.array([2.0]), np.array([10.0]), np.array([1.0]))
    assert c[0] == pytest.approx(20.0)


def test_a_soil_store_returns_what_it_takes_over_its_own_time():
    from fdmr_plugins.transport.land import SoilStore

    dt, w = 3600.0, 1e6  # a 1 hm3 root zone
    law = SoilStore(np.array([w]), dt)
    # It takes 2 m3/s at 10 and drains 1 m3/s (the rest evaporates): the drain tends to 20,
    # approached over the store's time w / 1 m3/s, from the given 1.
    tau = w / 1.0
    c = [law.conc(np.array([1.0]), np.array([2.0]), np.array([10.0]), np.array([1.0]))[0] for _ in range(int(tau // dt))]
    assert c[0] == 1.0
    assert c[-1] == pytest.approx(20.0 - 19.0 * np.exp(-1.0), rel=0.01)  # one store's time: 1 - 1/e of the way
    for _ in range(int(10 * tau // dt)):
        c = law.conc(np.array([1.0]), np.array([2.0]), np.array([10.0]), np.array([1.0]))[0]
    assert c == pytest.approx(20.0, rel=1e-3)
    # The salt is kept: what it took, less what it returned, is what it holds less what it started with.
    assert law.taken[0] - law.returned[0] == pytest.approx(law.s[0] - w * 1.0, rel=1e-9)


def test_a_soil_store_holds_a_dry_seasons_salt_for_the_wet_season():
    from fdmr_plugins.transport.land import SoilStore

    dt, w = 86_400.0, 2e6  # winter drains it in 23 days, summer in 230
    law = SoilStore(np.array([w]), dt)
    # Summer: takes 1 m3/s at 5, drains 0.1. Winter: takes nothing, drains 1 (rain leaching the root zone).
    summer = [law.conc(np.array([1.0]), np.array([1.0]), np.array([5.0]), np.array([0.1]))[0] for _ in range(150)]
    winter = [law.conc(np.array([1.0]), np.array([0.0]), np.array([5.0]), np.array([1.0]))[0] for _ in range(150)]
    assert summer[-1] > 5.0 * 3  # salt builds up while the land evaporates its water
    assert winter[0] == pytest.approx(summer[-1], rel=0.01) and winter[-1] < winter[0] / 10  # and leaches out after
    assert law.s[0] >= 0.0


def test_the_lands_own_salt_lifts_the_store_by_its_rate_over_the_drain():
    """A source the land adds (#191) is held and returned like the salt it
    takes: at its level the drain carries what comes in, the node's and the
    land's, over the water it returns."""
    from fdmr_plugins.transport.land import SoilStore

    dt, w = 3600.0, 1e6
    law = SoilStore(np.array([w, w]), dt, np.array([0.0, 5.0]))  # 5 (concentration x m3/s) on the second unit
    for _ in range(int(12 * w // dt)):
        c = law.conc(np.array([1.0, 1.0]), np.array([2.0, 2.0]), np.array([10.0, 10.0]), np.array([1.0, 1.0]))
    assert c[0] == pytest.approx(20.0, rel=1e-3)
    assert c[1] == pytest.approx(25.0, rel=1e-3)  # (2 x 10 + 5) / 1
    assert law.added[1] == pytest.approx(5.0 * dt * int(12 * w // dt)) and law.added[0] == 0.0
    # Salt is kept, the land's own counted in.
    assert law.taken[1] + law.added[1] - law.returned[1] == pytest.approx(law.s[1] - w * 1.0, rel=1e-9)


def test_a_soil_store_can_start_where_a_pass_before_ended():
    from fdmr_plugins.transport.land import SoilStore

    law = SoilStore(np.array([1e6, 1e6]), 3600.0, start=np.array([np.nan, 30.0]))
    c = law.conc(np.array([1.0, 1.0]), np.array([0.0, 0.0]), np.array([10.0, 10.0]), np.array([0.0, 0.0]))
    assert c[0] == 1.0 and c[1] == 30.0  # NaN keeps the drain's given salinity


def test_a_land_types_salt_sources_are_per_area_per_year(tmp_path):
    import json

    from fdmr_plugins.transport.land import YEAR_S, load_sources, parse_law, source_rates

    (tmp_path / "land.toml").write_text('''
[salt]
tds_per_ec = { value = 0.5, unit = "mg/L per uS/cm", source = ["test"] }

[[land_type]]
type = "farm"
available_water = { lowland = { value = 0.2, unit = "1", source = ["test"] }, upland = { value = 0.1, unit = "1", source = ["test"] } }
root_depth = { lowland = { value = 1.0, unit = "m", source = ["test"] }, upland = { value = 1.0, unit = "m", source = ["test"] } }

[land_type.salt_source.groundwater]
water = { lowland = { value = 0.5, unit = "m/yr", source = ["test"] }, upland = { value = 0.2, unit = "m/yr", source = ["test"] } }
conc = { lowland = { value = 2000.0, unit = "uS/cm", source = ["test"] }, upland = { value = 1000.0, unit = "uS/cm", source = ["test"] } }

[land_type.salt_source.peat]
rate = { lowland = { value = 50.0, unit = "g/m2/yr", source = ["test"] } }

[land_type.salt_source.fertilizer]
rate = { lowland = { value = 30.0, unit = "uS/cm m/yr", source = ["test"] }, upland = { value = 30.0, unit = "uS/cm m/yr", source = ["test"] } }
''', encoding="utf-8")
    (tmp_path / "land_units.json").write_text(json.dumps({"units": {
        "7": {"farm": {"lowland": 100.0, "upland": 300.0}}, "8": {"farm": {"upland": 10.0}}}}), encoding="utf-8")
    r = source_rates(tmp_path)["farm"]
    assert r["groundwater"]["lowland"] * YEAR_S == pytest.approx(1000.0)  # 0.5 m/yr at 2000 uS/cm
    assert r["peat"]["lowland"] * YEAR_S == pytest.approx(100.0)  # 50 g/m2/yr at 0.5 mg/L per uS/cm
    assert r["peat"]["upland"] == 0.0  # peat only where the type gives it
    gw = load_sources(tmp_path, ["groundwater"])
    assert gw[7] * YEAR_S == pytest.approx(100.0 * 1000.0 + 300.0 * 200.0)
    every = load_sources(tmp_path, ["all"])
    assert every[8] * YEAR_S == pytest.approx(10.0 * (200.0 + 30.0))
    assert load_sources(tmp_path, []) == {}
    with pytest.raises(ValueError):
        load_sources(tmp_path, ["volcanoes"])
    assert parse_law("soil-store+groundwater+peat") == ("soil-store", ("groundwater", "peat"))
    assert parse_law("prescribed") == ("prescribed", ())
    with pytest.raises(ValueError):
        parse_law("prescribed+peat")


def test_the_regions_land_types_give_their_own_salt_with_sources():
    import tomllib
    from pathlib import Path

    from fdmr_plugins.transport.land import load_sources, source_rates

    region = Path(__file__).resolve().parents[2] / "regions" / "sf-bay-delta"
    rates = source_rates(region)
    assert {"groundwater", "fertilizer", "peat"} <= set(rates["farmed-island"])
    assert rates["farmed-island"]["peat"]["upland"] == 0.0 < rates["farmed-island"]["peat"]["lowland"]
    doc = tomllib.loads((region / "land.toml").read_text(encoding="utf-8"))
    for t in doc["land_type"]:
        for src in t.get("salt_source", {}).values():
            for part in ("rate", "water", "conc"):
                for v in src.get(part, {}).values():
                    assert v["source"], "every value carries its source"
    assert all(v >= 0.0 for v in load_sources(region, ["all"]).values())


def test_the_regions_land_units_have_a_store_each():
    from pathlib import Path

    from fdmr_plugins.transport.land import load_types, load_units

    region = Path(__file__).resolve().parents[2] / "regions" / "sf-bay-delta"
    types = load_types(region)
    assert types["farmed-island"]["lowland"] == pytest.approx(0.22 * 1.219)
    stores = load_units(region)
    assert len(stores) > 250 and all(v > 0 for v in stores.values())
    # DeltaCD's 680,266 acres of Delta subareas and 114,242 of Suisun Marsh, a quarter-metre store or so each.
    total = sum(stores.values())
    assert 0.2 * 794_508 * 4046.86 < total < 0.4 * 794_508 * 4046.86


def test_a_drain_and_a_diversion_at_one_node_each_carry_their_own_salt():
    """A drain bringing 2 m3/s at 100 and a diversion taking 2 m3/s at one node:
    the drain's salt mixes in and the diversion takes the node's water, as
    QUAL has it, rather than the two netted into nothing (#128)."""
    net = line(1, length=2_000.0, cell=200.0)
    area, q, dt = 100.0, 10.0, 60.0
    tr = Transport(net, np.array([area * 2_000.0]), conc=1.0)
    for _ in range(2000):
        tr.step(steady(net, q, area, dt, np.array([q, 2.0]), np.array([q * 1.0, 2.0 * 100.0]),
                       node_outflow=np.array([0.0, q + 2.0])))
    assert tr.cn[1] == pytest.approx((q * 1.0 + 2.0 * 100.0) / (q + 2.0), rel=1e-6)
    assert tr.mass() - tr.inn + tr.out == pytest.approx(1.0 * area * 2_000.0, rel=1e-9)


def test_waters_optional_fields_go_by_name():
    """A step's optional flows are named, not placed: positionally, one
    per-node array went in for another and a run failed (#173)."""
    with pytest.raises(TypeError):
        Water(60.0, np.ones(1), np.zeros((1, 2)), None, None, np.zeros(2))


def _variance(tr):
    return float((tr.c ** 2 * tr.v).sum())


def test_the_variance_budget_closes_and_tells_the_schemes_mixing_from_dispersion():
    # Burchard and Rennau's budget, online (#156): what the cells' variance lost is what the scheme
    # and dispersion took, to rounding, with nothing coming in or going out.
    net = line(1, length=20_000.0, lam=0.0, cell=200.0)
    v = np.array([500.0 * 20_000.0])
    tr = Transport(net, v, scheme="upwind", variance=True)
    x = (np.arange(net.cells) + 0.5) * 200.0
    tr.c = np.where((x > 3000) & (x < 5000), 10.0, 0.0)
    for _ in range(200):  # still water: nothing moves, nothing mixes
        tr.step(Water(60.0, v, np.array([[0.0, 0.0]])))
    assert tr.mix_scheme.sum() == pytest.approx(0.0, abs=1e-9) and tr.mix_dispersion.sum() == 0.0

    # Upwind along a channel, no dispersion: all the variance lost is the scheme's.
    tr = Transport(net, v, scheme="upwind", variance=True)
    tr.c = np.where((x > 3000) & (x < 5000), 10.0, 0.0)
    before = _variance(tr)
    inflow, load = np.array([250.0, -250.0]), np.array([0.0, 0.0])
    for _ in range(100):  # 0.5 m/s for 6,000 s: the slug 3 km on, far from the channel's end
        tr.step(steady(net, 250.0, 500.0, 60.0, inflow, load))
    lost = before - _variance(tr)
    assert lost > 0.2 * before
    assert tr.mix_scheme.sum() == pytest.approx(lost, rel=1e-9) and tr.mix_dispersion.sum() == 0.0
    assert tr.mix_scheme.min() >= -1e-6 * before



def test_dispersion_takes_its_share_and_the_rest_is_the_schemes():
    net = line(1, length=20_000.0, lam=200.0, cell=200.0)
    v = np.array([500.0 * 20_000.0])
    tr = Transport(net, v, variance=True)
    x = (np.arange(net.cells) + 0.5) * 200.0
    tr.c = np.exp(-0.5 * ((x - 5000.0) / 400.0) ** 2)
    before = _variance(tr)
    for _ in range(200):
        tr.step(steady(net, 250.0, 500.0, 60.0, np.array([250.0, -250.0]), np.zeros(2)))
    lost = before - _variance(tr)
    took = tr.mix_scheme.sum() + tr.mix_dispersion.sum()
    assert took == pytest.approx(lost, rel=1e-9)
    assert tr.mix_dispersion.sum() > 0 and tr.mix_scheme.sum() >= 0.0


def test_a_junction_that_only_passes_water_on_mixes_nothing_of_its_own():
    # The front through ten channels end to end (#156): limited through the junctions, the scheme
    # mixes no more than in one channel, and the junctions mix nothing; upwind at every end, they do.
    def run(n_channels, scheme):
        length = 40_000.0 / n_channels
        net = line(n_channels, length=length, cell=200.0)
        v = np.full(n_channels, 500.0 * length)
        tr = Transport(net, v, scheme=scheme, variance=True)
        x = (np.arange(net.cells) + 0.5) * 200.0
        tr.c = np.exp(-0.5 * ((x - 10_000.0) / 600.0) ** 2)
        inflow = np.zeros(n_channels + 1)
        inflow[0], inflow[-1] = 139.0, -139.0
        for _ in range(600):
            tr.step(Water(60.0, v, np.full((n_channels, 2), 139.0), node_inflow=inflow,
                          node_load=np.zeros(n_channels + 1)))
        return tr.mix_scheme.sum(), tr.mix_junction.sum()

    one, _ = run(1, "tvd-van-leer")
    ten, at_nodes = run(10, "tvd-van-leer")
    assert ten == pytest.approx(one, rel=1e-9) and abs(at_nodes) < 1e-9 * one
    inner, _ = run(10, "tvd-van-leer-inner")
    assert inner > 1.2 * one

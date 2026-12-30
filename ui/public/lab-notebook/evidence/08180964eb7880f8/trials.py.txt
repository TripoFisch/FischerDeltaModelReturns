"""Isolated air and bottom mechanisms, without access to any verification data."""
import json
from pathlib import Path
import sys
import numpy as np

from fdmr_plugins.dsm2 import operated_quality as oq
from fdmr_plugins.river_routing import heat
from fdmr_runner import delta
from extract import inputs


def daily_cycle(data):
    i = (data['issue'] - data['start']) // data['step']
    for var in data['weather']:
        # Carry the same clock hour only, never tomorrow's observed weather.
        a = np.array(data['weather'][var], dtype=float)
        days = a[i-7*96+1:i+1].reshape(7, 96)
        assert np.isfinite(days).all()
        a[i+1:] = np.resize(days.mean(axis=0), len(a)-i-1)
        data['weather'][var] = a


def bulk(surface, data, clock, ch, ce):
    p = 100. * np.interp(clock, data['start'] + data['step']*np.arange(len(data['weather']['air_pressure'])),
                         data['weather']['air_pressure'])
    if np.any((p < 70000) | (p > 110000)):
        raise ValueError('unsupported pressure units')
    original = surface.step
    flux = heat.net_flux
    # Use the identical shortwave and longwave radiation; substitute bulk sensible and latent terms.
    def exchange(tw, ta, td, wind, rs, cloud):
        air = heat.vapour_mmhg(td)
        legacy = (19. + .95 * (wind * heat.WIND_7M)**2) * heat.CAL_CM2_D
        radiation = flux(tw, ta, td, wind, rs, cloud) + legacy * (heat.BOWEN * (tw-ta) +
                                                                  heat.vapour_mmhg(tw) - air)
        pressure = p[surface.r]

        def humidity(e):
            v = e*133.322368
            return .622*v/(pressure-.378*v)

        q = humidity(air)
        density = pressure / (287.05*(ta+273.15)*(1.+.608*q))
        sensible = ch*1005.*(tw-ta)
        latent = ce*(2.501e6 - 2370.*tw)*(humidity(heat.vapour_mmhg(tw))-q)
        return radiation - density*wind*(sensible+latent)

    def apply(r, *a):
        surface.r = r
        original(r, *a)

    heat.net_flux = exchange  # isolated process, restored by caller
    surface.step = apply
    return flux


def replace_bed(bed, mode):
    def update(record, tr, geometry, flow, dt):
        net = tr.net
        ch = net.channel_of
        top = geometry.surface[record, ch]/net.n[ch]
        cross = tr.v/net.dx
        fraction = (np.arange(net.cells)-net.first[ch]+.5)/net.n[ch]
        q = flow[ch, 0]*(1.-fraction) + flow[ch, 1]*fraction
        inv = np.divide(1., cross, out=np.zeros_like(cross), where=cross > 0)
        tau = 9810.*(geometry.manning[ch]*q*inv)**2 * np.cbrt(geometry.perimeter[record, ch]*inv)
        capacity = dt*top*bed.coefficient*np.maximum(tau/bed.tau - 1., 0.)
        suspended = tr.c*tr.v / 1000.
        kd = np.divide(bed.ws*dt*top, tr.v, out=np.zeros_like(top), where=tr.v>0)
        if mode == 'slack':
            kd *= np.maximum(0., 1.-tau/bed.tau)
        deposited = suspended * -np.expm1(-kd)
        if mode == 'coupled':
            # Solve water mass with an erosion source until the active bed is exhausted.
            ratio = np.divide(-np.expm1(-kd), kd, out=np.ones_like(kd), where=kd>0)
            net_gain = np.minimum(bed.bed, capacity*ratio-deposited)
            erosion = np.maximum(0., net_gain)
            deposited = np.maximum(0., -net_gain)
        else:
            erosion = np.minimum(bed.bed, capacity)
        bed.bed -= erosion
        bed.bed += deposited
        tr.c[:] = np.divide(1000.*(suspended-deposited+erosion), tr.v, out=np.zeros_like(top), where=tr.v>0)
        if bed.bed.min() < 0:
            raise ValueError("negative active bed")
        bed.eroded += float(erosion.sum())
        bed.deposited += float(deposited.sum())
        bed.transferred = -1000.*float(bed.bed.sum())

    bed.step = update


def run(work, base, mode):
    g, water, geometry, data = inputs(work, base)
    cfg = delta.load(Path('regions/sf-bay-delta'))
    clock = oq.clock_of(g, water)
    times = clock[(clock % oq.STEP == 0) | (clock == clock[0])]
    field = 'ssc' if mode in ('slack','coupled','inherited') else 'temperature'
    if mode.endswith('cycle'):
        daily_cycle(data)
    src, init, surface = oq.forcing(data, cfg, field, g, clock)
    original_flux = heat.net_flux
    if mode.startswith('neutral'):
        bulk(surface, data, clock, .0011, .0011)
    elif mode.startswith('lake'):
        bulk(surface, data, clock, .0014, .001)
    elif mode in ('coupled','slack'):
        replace_bed(surface, mode)
    elif mode == 'inherited':
        warm = oq.surface_exchange.FineBed(cfg['sediment']['scalars'], g.net)
        stop = int(np.searchsorted(clock, data['issue']))
        assert clock[stop] == data['issue']
        oq.qd.run(water, src, g, 1, stop, [], init, every=water.records,
                  concentration_unit='mg/L', tally=lambda r, tr, flow, *_: warm.step(r, tr, geometry, flow, g.dt))
        surface.bed[:] = warm.bed
        start = float(surface.bed.sum())
        original_step = surface.step

        def inherited(*args):
            original_step(*args)
            surface.transferred += 1000.*start
        surface.step = inherited
    elif mode != 'cycle':
        raise ValueError(mode)
    try:
        layer, budget = oq.carry(field, g, water, times, geometry, (src, init, surface), first=1)
    finally:
        heat.net_flux = original_flux
    if mode == 'inherited':
        budget['inherited_kg'] = start
    if mode == 'coupled':
        budget['flux_convention'] = 'sum of net transfers in each direction per cell per step'
    np.savez(work/(mode+'.npz'), times=times, channels=layer.channels)
    print(json.dumps(dict(mode=mode, field=field, budget=budget), indent=2))


if __name__ == '__main__':
    run(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])

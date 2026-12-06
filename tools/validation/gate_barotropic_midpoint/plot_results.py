"""Static scientific summary; reads retained states and scores only."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import NullFormatter
import numpy as np


def energy(folder):
    dec = json.loads((folder/'declaration.json').read_text())
    with np.load(folder/'witness.npz') as data:
        value = .5*(dec['gravity']*np.sum(data['eta_m']**2*np.array(dec['storage_m2']), axis=1)
                    + np.sum(data['velocity_ms']**2*np.array(dec['area_m2'])*np.array(dec['distance_m']), axis=1))
        return data['time_s'], value


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('results', type=Path); p.add_argument('audit', type=Path); p.add_argument('output', type=Path)
    args = p.parse_args()
    report = json.loads(args.audit.read_text())
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.2), constrained_layout=True)
    for scheme, label, color in (('kick_drift', 'Linear kick/drift', '#b64b43'), ('midpoint', 'Midpoint', '#246b95')):
        time, value = energy(args.results/('coupled30-early-'+scheme))
        axes[0].semilogy(time/3600, value/value[0], color=color, label=label)
    axes[0].axvline(7538.772106/3600, ls='--', color='#b64b43', lw=1)
    axes[0].text(.98, .82, 'Dashed: baseline first\nnonpositive water depth', transform=axes[0].transAxes,
                 ha='right', va='top', fontsize=8, bbox={'facecolor': 'white', 'alpha': .85, 'edgecolor': 'none'})
    axes[0].set(xlabel='Elapsed hours (retained 30 s exchange clock)', ylabel='Energy metric / initial value', title='Common energy survives the clock')
    axes[0].legend(loc='upper left', fontsize=8)
    for mode, color in ((3, '#2a7975'), (11, '#a3691f'), (15, '#754e9c')):
        cases = [next(c for c in report['cases'] if c['id'] == f'phase-m{mode}-h{h}') for h in (.125, .25, .5)]
        axes[1].loglog([.125, .25, .5], [c['semidiscrete_relative_state_error'] for c in cases], 'o-', color=color, label=f'Mode {mode}')
    axes[1].set(xlabel='Time step (s)', ylabel='Relative weighted state error at 600 s', title='Time error refines at second order')
    axes[1].set_xticks([.125, .25, .5], ['0.125', '0.25', '0.5']); axes[1].legend(fontsize=8)
    axes[1].xaxis.set_minor_formatter(NullFormatter())
    time, value = energy(args.results/'prescribed-work')
    with np.load(args.results/'prescribed-work/witness.npz') as data:
        h = np.diff(time); eta_mid = (data['eta_m'][1:]+data['eta_m'][:-1])/2
        u_mid = (data['velocity_ms'][1:]+data['velocity_ms'][:-1])/2
        # Left boundary is edge external->cell, so positive inward flow supplies positive work.
        work = h*9.81*20000*u_mid[:, 0]*data['external_head_m'][:, 0]+h*9.81*np.sum(eta_mid*data['source_m3s'], axis=1)
    axes[2].plot(time, value, color='#246b95', label='State energy metric')
    axes[2].plot(time, np.r_[0., np.cumsum(work)], '--', color='#e29635', label='Cumulative discrete work')
    axes[2].set(xlabel='Elapsed seconds', ylabel='Energy / constant density (m⁵/s²)', title='Boundary work is explicitly accounted')
    axes[2].legend(fontsize=8)
    for ax in axes:
        ax.grid(alpha=.2)
    fig.suptitle('Manufactured fixed-coefficient prototype — no native/default change or field-skill claim', fontsize=13)
    fig.savefig(args.output, dpi=170)


if __name__ == '__main__':
    main()

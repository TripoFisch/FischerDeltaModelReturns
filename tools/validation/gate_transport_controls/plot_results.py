"""Plot the retained reversing-current control, without model execution."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('controls', type=Path, help='reconstructed raw controls directory')
    parser.add_argument('--output', type=Path, default=HERE/'evidence/summary.png')
    args = parser.parse_args()
    scores = json.loads((HERE/'evidence/scores.json').read_bytes())
    cases = {(c['dx_m'], c['target_advection_courant']): c
             for c in scores['cases'] if c['carrier'] == 'reversing_same'}
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6), constrained_layout=True)
    colors = ['#a93d49', '#c57a12', '#176b96']
    axes[0].stairs([0, 50, 0], [0, 1.5, 2.5, 4], color='#222222', linewidth=2, label='Exact return')
    for dx, color in zip([500.,250.,125.], colors, strict=True):
        case = cases[(dx,.002)]
        path = args.controls/case['case']/'snapshots.csv'
        with path.open(newline='') as stream:
            rows = [row for row in csv.DictReader(stream)
                    if row['profile']=='hat' and float(row['layer'])==0 and float(row['time_s'])==44712]
        rows.sort(key=lambda row:int(row['cell']))
        edges = [float(row['x_left_m'])/1000 for row in rows]+[4.]
        mass_density = [float(row['dye_kg'])/(dx/1000) for row in rows]
        axes[0].stairs(mass_density, edges, color=color, linewidth=1.8, label=f'{dx:g} m cells')
    axes[0].set(xlabel='Distance around periodic channel (km)', ylabel='Dye per channel length (kg/km)',
                title='After one reversing cycle, same 50 kg layer')
    axes[0].legend(frameon=False, fontsize=9)
    for offset, courant, label, color in [(-.17,.002,'Smaller step (C = 0.002)','#176b96'),
                                          (.17,.2,'Larger step (C = 0.2)','#d89927')]:
        values=[]
        for dx in [500.,250.,125.]:
            row=next(row for row in cases[(dx,courant)]['scores']
                     if row['profile']=='hat' and row['layer']==0 and row['time_s']==44712)
            values.append(100*row['tails']['0']['outside_support_mass_fraction'])
        bars=axes[1].bar(np.arange(3)+offset,values,width=.32,label=label,color=color)
        axes[1].bar_label(bars,fmt='%.1f%%',fontsize=9,padding=3)
    axes[1].set(xticks=np.arange(3),xticklabels=['500 m','250 m','125 m'],ylim=(0,85),
                ylabel='Dye outside original 1 km patch (%)',title='Conserved dye, substantial artificial spreading')
    axes[1].legend(frameon=False,fontsize=8,loc='upper right')
    for ax in axes:
        ax.spines[['top','right']].set_visible(False)
        ax.grid(axis='y',alpha=.18)
        ax.set_axisbelow(True)
    fig.suptitle('Actual transport kernel · physical mixing off · prescribed currents',fontsize=13)
    fig.savefig(args.output,dpi=170)


if __name__=='__main__':
    main()

"""Scientific summary from retained receipts; no new model execution."""
import argparse
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

p=argparse.ArgumentParser();p.add_argument('retained',type=Path);p.add_argument('output',type=Path)
args=p.parse_args()
modal=json.loads((args.retained/'returned/modal-b.json').read_text())
follow=json.loads((args.retained/'returned/variable-clock-mode15.json').read_text())
fig,axes=plt.subplots(2,1,figsize=(11.8,8.5),layout='constrained')
fig.suptitle('Gate hydraulic timing: a diagnosed instability, not a general repair',fontsize=16)
for name,label,color,style in [('coupled30','Coupled, clipped 30 s','#b33b32','-'),
                              ('replay30','Prescribed boundary, clipped 30 s','#e67e22','--'),
                              ('coupled30_equal','Coupled, equal partition','#176b91','-'),
                              ('replay30_equal','Prescribed boundary, equal partition','#49a6a6','--')]:
    rows=modal['cases'][name]['time_series']
    t=np.array([r['time_s'] for r in rows]);v=np.array([r['amplitude_by_mode_m'][26] for r in rows])
    axes[0].plot(t,np.where(v>0,v,np.nan),label=label,color=color,ls=style,lw=1.7)
axes[0].set_title('Fixed-boundary mode 27 was predicted before the new coupled runs',loc='left',fontsize=12)
axes[0].set_ylabel('Mode amplitude (m)')
axes[0].set_yscale('log');axes[0].legend(loc='upper left',fontsize=9)
axes[0].text(.99,.5,'Ideal initial cycle: 1.05916 per 30 s\nObserved early growth is lower than the ideal prediction',
             transform=axes[0].transAxes,ha='right',va='bottom',fontsize=9,
             bbox={'facecolor':'white','edgecolor':'#dddddd','alpha':.9})
axes[1].plot(follow['time_s'],follow['eta_and_eta_dot_amplitude_m'],color='#7b3294',lw=1.7)
axes[1].set_title('Changing exchange clocks still amplify periodic mode 15 under equal partition',loc='left',fontsize=12)
axes[1].set_ylabel('Surface/velocity mode amplitude (m)');axes[1].set_yscale('log')
axes[1].text(.03,.93,'Pre-run prediction: growth 0.0006448/s\nSmall but increasing disturbance; production defaults remain unchanged',
             transform=axes[1].transAxes,ha='left',va='top',fontsize=10,
             bbox={'facecolor':'white','edgecolor':'#dddddd','alpha':.9})
for ax in axes:
    ax.set_xlim(0,12000);ax.set_xlabel('Time (s)');ax.grid(True,alpha=.2,which='both')
fig.savefig(args.output,dpi=140)

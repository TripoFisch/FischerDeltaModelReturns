"""Plot the exact published before/after geometry without basemap interpolation."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection, PolyCollection
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
import numpy as np


def main():
    p=argparse.ArgumentParser();p.add_argument('geometry',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
    data={branch:{reach:json.loads((a.geometry/branch/(reach+'.json')).read_text()) for reach in ['bay','coast']} for branch in ['archived','repaired']}
    def signature(g,t):return tuple(sorted((g['x'][i],g['y'][i]) for i in t))
    old=data['archived']['bay'];oldtri={signature(old,t) for t in old['triangles']}
    fig,axes=plt.subplots(1,2,figsize=(12.2,6.1),sharex=True,sharey=True)
    for ax,(branch,title) in zip(axes,[('archived','Before: three transfer edges lack receiving water'),('repaired','After: Bay retains five source-supported triangles')]):
        for reach,color in [('coast','#9ccfca'),('bay','#a8c7ed')]:
            g=data[branch][reach];xy=np.c_[g['lon'],g['lat']];tri=np.array(g['triangles'])
            inside=np.any((xy[tri,0]>-122.57)&(xy[tri,0]<-122.48)&(xy[tri,1]>37.63)&(xy[tri,1]<37.68),axis=1)
            ax.add_collection(PolyCollection(xy[tri[inside]],facecolor=color,edgecolor='white',linewidth=.25))
        b=data[branch]['bay'];c=data[branch]['coast'];xy=np.c_[b['lon'],b['lat']]
        edges=np.array(b['edges']['coast'])
        ax.add_collection(LineCollection(xy[edges],colors='#3c4175',linewidths=1.4))
        if branch=='archived':
            cx=np.c_[c['x'],c['y']]
            shared={tuple(sorted(tuple(cx[i]) for i in edge)) for edge in c['edges']['bay']}
            missing=[e for e in edges if tuple(sorted((b['x'][i],b['y'][i]) for i in e)) not in shared]
            ax.add_collection(LineCollection(xy[np.array(missing)],colors='#b52238',linewidths=3.3,linestyles='dashed'))
        else:
            added=np.array([t for t in b['triangles'] if signature(b,t) not in oldtri])
            ax.add_collection(PolyCollection(xy[added],facecolor='#f2a76b',edgecolor='#a54a14',linewidth=.8))
        ax.set_title(title,fontsize=10,pad=12)
        ax.set_xlim(-122.57,-122.48);ax.set_ylim(37.63,37.68)
        ax.set_xticks(np.arange(-122.56,-122.479,.02))
        ax.set_aspect(1/np.cos(np.radians(37.65)))
        ax.set_xlabel('Longitude (degrees)');ax.grid(alpha=.15)
        dx=1000/(111195*np.cos(np.radians(37.65)))
        ax.plot([-122.565,-122.565+dx],[37.634,37.634],color='#263744',linewidth=2)
        ax.text(-122.565+dx/2,37.635,'1 km',ha='center',fontsize=8)
    axes[0].set_ylabel('Latitude (degrees)')
    legend=[Patch(facecolor='#a8c7ed',label='Bay mesh water'),Patch(facecolor='#9ccfca',label='Coastal mesh water'),
            Patch(facecolor='#f2a76b',label='Retained Bay-source water (1.57 km²)'),
            Line2D([0],[0],color='#b52238',lw=3,ls='--',label='Missing old receiver edges')]
    fig.legend(handles=legend,loc='lower center',ncol=2,frameon=False,bbox_to_anchor=(.5,.055),fontsize=9)
    fig.suptitle('Near-Pacifica ownership repair: exact serialized model geometry',fontsize=14)
    fig.text(.5,.018,'Blank areas are outside these model meshes; this is a geometry diagram, not observed shoreline or current validation.',ha='center',fontsize=9,color='#45525c')
    fig.subplots_adjust(top=.85,bottom=.25,wspace=.1)
    a.out.parent.mkdir(parents=True,exist_ok=True);fig.savefig(a.out,dpi=180);plt.close(fig)


if __name__=='__main__':main()

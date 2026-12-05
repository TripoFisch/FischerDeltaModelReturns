"""Portable geographic evidence plot. Dependencies: NumPy and Matplotlib."""
import argparse
import json
from pathlib import Path
import numpy as np


def boundary(lon,lat,tri):
    edges=np.sort(np.concatenate([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]),axis=1)
    unique,count=np.unique(edges,axis=0,return_counts=True)
    xy=np.c_[lon,lat]
    return xy[unique[count==1]]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--geometry',type=Path,required=True)
    p.add_argument('--ownership',type=Path,required=True)
    p.add_argument('--coverage',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    with np.load(a.geometry) as z: g={k:z[k] for k in z.files}
    with np.load(a.ownership) as z: d={k:z[k] for k in z.files}
    coverage=json.loads(a.coverage.read_text())
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection
    from matplotlib.patches import Rectangle
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.titleweight':'bold'})
    fig,axes=plt.subplots(1,2,figsize=(12.6,6.6),gridspec_kw={'width_ratios':[1,1.05]})
    bay=boundary(g['full_bay_lon'][g['bay_used']],g['full_bay_lat'][g['bay_used']],g['bay_serialized_triangles'])
    coast=boundary(g['coast_lon'],g['coast_lat'],g['coast_serialized_triangles'])
    finite=d['radar_finite'].any(axis=0)
    in_bay,in_coast=d['bay_triangle']>=0,d['coast_triangle']>=0
    groups=[('Bay-owned',in_bay&~in_coast,'#19768d'),('Coast-owned',in_coast&~in_bay,'#d88d2d'),
            ('Overlap',in_bay&in_coast,'#945fbb'),('Outside both',~in_bay&~in_coast,'#9b9994')]
    for ax in axes:
        ax.set_facecolor('#f7f7f3')
        ax.add_collection(LineCollection(bay,colors='#12596b',linewidths=.65,alpha=.85))
        ax.add_collection(LineCollection(coast,colors='#b66b15',linewidths=.6,alpha=.75))
        for label,selected,color in groups:
            kept=selected&finite
            ax.scatter(d['lon'][kept],d['lat'][kept],s=8 if ax is axes[0] else 19,c=color,label=label,alpha=.8,linewidths=0)
        ax.add_patch(Rectangle((-122.65,37.72),.25,.18,fill=False,edgecolor='#323c47',lw=1.4,ls='--'))
        ax.plot(-122.4783,37.8199,marker='*',ms=11,color='#be4341',mec='white',mew=.6)
        ax.set_xlabel('Longitude')
        ax.set_ylabel('Latitude')
        ax.grid(alpha=.18)
        ax.set_aspect(1/np.cos(np.deg2rad(37.8)))
        ax.ticklabel_format(style='plain',useOffset=False)
    axes[0].set(xlim=(-123.7,-122.25),ylim=(37.2,38.3),title='Observation support and actual model owner')
    axes[1].set(xlim=(-122.72,-122.32),ylim=(37.66,37.96),title='Near-Gate region: the omitted Bay-owned water')
    axes[1].set_xticks([-122.7,-122.6,-122.5,-122.4])
    axes[1].annotate('Golden Gate',(-122.4783,37.8199),xytext=(8,-19),textcoords='offset points',color='#963b39',fontsize=9)
    axes[0].legend(loc='lower left',framealpha=.95,fontsize=8,markerscale=1.7)
    near=coverage['stages']['all']['near_Gate']
    fig.suptitle('The offshore radar contest did not include the near-Gate Bay-owned mesh',x=.05,ha='left',fontsize=15,fontweight='bold')
    fig.text(.05,.885,f"Dashed box: {near['raw']['pairs']:,} finite radar vectors · {near['raw']['observed_cells']} observed cells · {near['raw']['hours']} hours\nAll belong to the Bay mesh; the coastal mesh contains no grid cell in this box.",fontsize=10,color='#34434a')
    fig.text(.05,.055,'Dots mark radar locations with at least one finite vector, not dye or concentration. Color denotes actual serialized-mesh containment.\nOutlines use source-node longitude/latitude: approximate at serialized-coordinate rounding scale; classifications use actual model XY.\nFrozen window: 21 Nov–5 Dec 2026 UTC. Radar support is not a full quality certification; no map tiles or coastline truth are implied.',fontsize=8.2,color='#4c5559')
    fig.subplots_adjust(left=.065,right=.98,bottom=.20,top=.79,wspace=.3)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(a.output,dpi=160,facecolor='white',metadata={'Software':'Matplotlib; frozen Bay nearshore ownership diagnostic'})


if __name__=='__main__':
    main()

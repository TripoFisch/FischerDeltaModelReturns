"""Plot retained boundary geography only; no observation or model score."""
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
import numpy as np

ROOT = Path(__file__).resolve().parent
features = json.loads((ROOT/'evidence/offline/available-cuts.geojson').read_text())['features']
with np.load(ROOT.parent/'gate_operator_ladder/evidence/coarse-mesh.npz', allow_pickle=False) as a:
    lon, lat, triangles, depth = (a[k] for k in ('lon','lat','tri','depth'))
fig, axes = plt.subplots(1, 2, figsize=(11, 5), layout='constrained')
colors = {'historical_SFBOFS_open_boundary':'#72569b', 'modern_Bay_to_coast':'#15868a',
          'modern_coast_outer_boundary':'#466aa5', 'existing_Golden_Gate_parcel_reference':'#a12d43'}
labels = {'historical_SFBOFS_open_boundary':'2017 SFBOFS open boundary (46 edges)',
          'modern_Bay_to_coast':'2026 Bay/coast seam (66 edges)',
          'modern_coast_outer_boundary':'2026 carrier outer boundary (94 edges)',
          'existing_Golden_Gate_parcel_reference':'Map-chosen Gate parcel line'}
for name, color in colors.items():
    lines = [f['geometry']['coordinates'] for f in features if f['properties']['cut']==name]
    for ax in axes:
        ax.add_collection(LineCollection(lines, colors=color, linewidths=1.8, label=labels[name]))
axes[0].set(xlim=(-124.25,-121.7),ylim=(36.7,38.55),title='Retained regional boundaries')
axes[0].legend(loc='lower left',fontsize=8)
field = axes[1].tripcolor(lon,lat,triangles,depth,shading='flat',cmap='Blues',vmin=0,vmax=110,zorder=-1)
axes[1].set(xlim=(-122.56,-122.38),ylim=(37.77,37.87),title='Gate reference on 2017 coarse model depth')
axes[1].set_xticks([-122.55,-122.50,-122.45,-122.40])
axes[1].text(-122.553,37.778,'Bay–Gate and Gate–coast replacement ports\nare not yet declared or surveyed here.',fontsize=9,
             bbox={'facecolor':'white','alpha':.9,'edgecolor':'none'})
fig.colorbar(field,ax=axes[1],label='Retained model depth (m); datum tie unresolved',shrink=.75)
for ax in axes:
    ax.set_xlabel('Longitude (degrees east)');ax.set_ylabel('Latitude (degrees north)')
    ax.grid(alpha=.2);ax.set_aspect(1/np.cos(np.deg2rad(37.8)))
fig.suptitle('Available geometry is not yet a two-port Gate replacement',fontsize=14)
fig.supxlabel('Different model periods remain separate. Source metric bridge is conditional; no surveyed absolute datum is implied.',fontsize=9)
target=ROOT/'evidence/available-boundaries.png'
if target.exists():
    raise FileExistsError(target)
fig.savefig(target,dpi=145)
plt.close(fig)

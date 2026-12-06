import json,hashlib,sys
from pathlib import Path
from fdmr_runner.handoff import network_to_mesh
from fdmr_plugins.roms import mesh
from fdmr_plugins.fvcom.mesh import Locator
import numpy as np
p=Path(sys.argv[1]);out=Path(sys.argv[2])
net=json.loads((p/'rhine-meuse-geometry-tidal.json').read_text())
old=json.loads((p/'rhine-meuse-geometry-sea.json').read_text())
m=mesh.Mesh.load(p/'candidate-local-final/candidate-mesh.npz')
new=mesh.geometry(m,'sea',mesh.edges(m,None))
result={}
for name,g in [('before',old),('after',new)]:
 h=network_to_mesh('tidal',net,'sea',g,['nieuwe-waterweg-mouth','hartelkanaal','ws-vlissingen-terneuzen'])
 for c in h['cuts']:
  c['channel_id']=net['elements'][c['element']]['id'];c['channel_name']=net['elements'][c['element']].get('name')
  loc=Locator(np.asarray(g['x']),np.asarray(g['y']),np.asarray(g['triangles']))
  c['receiving_xy_in_mesh']=bool(loc.find(np.array([c['x']]),np.array([c['y']]))[0]>=0)
 result[name]=h
result['same_cut_channels'] = {(c['element'],c['inside']) for c in result['before']['cuts']}=={(c['element'],c['inside']) for c in result['after']['cuts']}
assert all(c['receiving_xy_in_mesh'] for c in result['after']['cuts'])
from shapely.geometry import Point,Polygon
from shapely.ops import unary_union,nearest_points,transform
lat0=51.85
project=lambda g:transform(lambda x,y,z=None:(np.asarray(x)*111195*np.cos(np.radians(lat0)),np.asarray(y)*111195),g)
poly=unary_union([Polygon(np.c_[new['lon'],new['lat']][t]) for t in new['triangles']])
result['gaps']=[]
for cut in result['before']['cuts']:
 line=net['lines'][cut['element']];xy=line[0 if cut['inside']=='up' else -1];pt=Point(xy);near=nearest_points(project(pt),project(poly))[1]
 result['gaps'].append({'channel':cut['channel_name'],'original_inside_endpoint':xy,'distance_to_supported_mesh_m':project(pt).distance(project(poly)),'nearest_mesh_lonlat':[near.x/(111195*np.cos(np.radians(lat0))),near.y/111195]})
result['scope']='Geometry ownership/transfer check, not a test of flow or salt continuity between prescribed models.'
result['source_sha256']={f:hashlib.sha256((p/f).read_bytes()).hexdigest() for f in ['rhine-meuse-geometry-tidal.json','rhine-meuse-geometry-sea.json','candidate-local-final/candidate-mesh.npz']}
out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))

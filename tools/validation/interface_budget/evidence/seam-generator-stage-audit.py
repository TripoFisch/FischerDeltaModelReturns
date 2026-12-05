import json,hashlib
from pathlib import Path
import numpy as np
from fdmr_plugins import meshjoin
from fdmr_plugins.roms import grid,mesh
root=Path('/srv/fdmr-compute/research/whole-system-hour-20261204f')
bay=root/'bay/input/bay_publication';bid=json.loads((bay/'reach.json').read_text())['id'];p=json.loads((bay/'geometry'/f'{bid}.json').read_text());p['join']=p['edges']['coast']
g=grid.Grid.load(root/'bay/input/coast/grid.npz');jn=np.unique(np.asarray(p['join']));mapping={int(v):i for i,v in enumerate(jn)};jed=np.array([[mapping[a],mapping[b]] for a,b in p['join']]);stages=[];state={}
def capture(label,tri,nj):
 edges={tuple(x) for x in meshjoin.edges_of(tri).tolist()};bound={tuple(x) for x in meshjoin.boundary_edges(tri).tolist()}
 status=[]
 for original,relative in zip(p['join'],jed):
  edge=tuple(sorted(relative+nj));status.append({'bay_edge':original,'exists':edge in edges,'boundary':edge in bound})
 stages.append({'stage':label,'triangles':len(tri),'missing':[r['bay_edge'] for r in status if not r['exists']],'not_boundary':[r['bay_edge'] for r in status if not r['boundary']]})
original_overlaps=meshjoin.overlaps
def overlaps(px,py,tri,*args):
 nj=len(px)-len(jn);state['nj']=nj;capture('Delaunay before overlap screening',tri,nj);bad=original_overlaps(px,py,tri,*args);capture('After overlap screening',tri[~bad],nj);return bad
meshjoin.overlaps=overlaps
original_largest=meshjoin.largest_piece
def largest(tri):
 capture('After wet/short screening, before connectivity',tri,state['nj']);keep=original_largest(tri);capture('After largest connected component',tri[keep],state['nj']);return keep
meshjoin.largest_piece=largest
m=mesh.build(g,p)
report={'stages':stages,'final_nodes':len(m.x),'final_triangles':len(m.tri),'requested_join_edges':len(p['join']),'published_join_edges':len(m.join),'input_sha256':{str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in [root/'bay/input/coast/grid.npz',bay/'geometry'/f'{bid}.json']},'source_sha256':{str(Path(mod.__file__)):hashlib.sha256(Path(mod.__file__).read_bytes()).hexdigest() for mod in [meshjoin,mesh]}}
(root/'seam-generator-stage-audit.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))

"""Check actual recipient-water support, not just matching join nodes."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree

def main():
    p=argparse.ArgumentParser();p.add_argument('--probe',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    bp=a.probe/'geometry/bay.json';cp=a.probe/'geometry/coast.json';b=json.loads(bp.read_text());c=json.loads(cp.read_text());ct=np.array(c['triangles']);xy=np.c_[c['x'],c['y']];bxy=np.c_[b['x'],b['y']]
    counts={}
    for t in ct:
        for j in range(3):
            edge=tuple(sorted([int(t[j]),int(t[(j+1)%3])]))
            counts[edge]=counts.get(edge,0)+1
    boundary=np.array([e for e,n in counts.items() if n==1]);named={tuple(sorted(e)):name for name,es in c['edges'].items() for e in es}
    start=xy[boundary[:,0]];direction=xy[boundary[:,1]]-start
    origin=xy[ct[:,0]];v0=xy[ct[:,1]]-origin;v1=xy[ct[:,2]]-origin;den=v0[:,0]*v1[:,1]-v0[:,1]*v1[:,0]
    def check(point):
        d=point-origin;u=(d[:,0]*v1[:,1]-d[:,1]*v1[:,0])/den;v=(v0[:,0]*d[:,1]-v0[:,1]*d[:,0])/den
        inside=np.flatnonzero((u>=-1e-8)&(v>=-1e-8)&(u+v<=1+1e-8))
        f=np.clip(((point-start)*direction).sum(axis=1)/(direction*direction).sum(axis=1),0,1);nearest=start+f[:,None]*direction;dist=np.linalg.norm(nearest-point,axis=1);k=int(dist.argmin())
        return {'containing_triangles':inside.tolist(),'nearest_recipient_boundary_m':float(dist[k]),'nearest_boundary_nodes':boundary[k].tolist(),'nearest_boundary_kind':named.get(tuple(boundary[k]),'shore'),'nearest_boundary_xy':nearest[k].tolist(),'within_5000m_recovery_range':bool(len(inside) or dist[k]<=5000)}
    bn=np.unique(b['edges']['coast']);cn=np.unique(c['edges']['bay']);dist,_=cKDTree(xy[cn]).query(bxy[bn]);missing=set(int(v) for v in bn[dist>.2]);edges=[]
    for e in b['edges']['coast']:
        if not missing.intersection(e):continue
        samples=[]
        for f in [0,.25,.5,.75,1]:samples.append({'fraction':f,**check(bxy[e[0]]*(1-f)+bxy[e[1]]*f)})
        edges.append({'bay_edge':e,'lon_lat':[[b['lon'][i],b['lat'][i]] for i in e],'samples':samples})
    diagonal=[]
    for e in boundary:
        if 1156 in e:diagonal.append({'nodes':e.tolist(),'lon_lat':[[c['lon'][i],c['lat'][i]] for i in e],'kind':named.get(tuple(e),'shore')})
    result={'input_sha256':{'bay_geometry':hashlib.sha256(bp.read_bytes()).hexdigest(),'coast_geometry':hashlib.sha256(cp.read_bytes()).hexdigest()},'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'method':'Explicit point-in-triangle barycentric containment and Euclidean point-to-segment distance to ALL recipient boundary edges; source Bay edge endpoints and quarterpoints. Fixed diagnostic prompted by screenshot, not field validation.','unmatched_nodes':sorted(missing),'source_edges':edges,'endpoint_boundaries':diagonal,'interpretation':'Missing recipient water is distinct from a nonconforming but covering mesh. Within5km nearest-boundary recovery suggests handoff can relocate a parcel instead of lose mass; this geometric audit does not execute native receive or guarantee wet receiving depth.'}
    a.out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))

if __name__=='__main__':main()

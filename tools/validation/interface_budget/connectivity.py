"""Published mesh connectivity and Eulerian current controls near user probes."""
import argparse,datetime as dt,json
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from run import epoch,load_fields


def main():
    p=argparse.ArgumentParser();p.add_argument('--probe',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    g=json.loads((a.probe/'geometry/bay.json').read_text());tri=np.array(g['triangles']);depth=np.array(g['depth_m']);lon=np.array(g['lon']);lat=np.array(g['lat'])
    owners={};pairs=[]
    for i,t in enumerate(tri):
        for j in range(3):
            e=tuple(sorted([int(t[j]),int(t[(j+1)%3])]))
            if e in owners:pairs.append((owners[e],i))
            else:owners[e]=i
    pairs=np.array(pairs);rr=np.r_[pairs[:,0],pairs[:,1]];cc=np.r_[pairs[:,1],pairs[:,0]]
    coast=np.array([owners[tuple(sorted(e))] for e in g['edges']['coast']]);gate=np.array(list(g['mouth']['inside']))=='1'
    nodes=np.array(g['edges']['coast']).ravel();targets={'Chipps':(-121.91427,38.0495),'Richmond':(-122.43,37.91),'GoldenGate_inside':(-122.467,37.807)}
    centlon=lon[tri].mean(axis=1);centlat=lat[tri].mean(axis=1)
    source={k:int(np.argmin(((centlon-lo)*np.cos(np.radians(la)))**2+(centlat-la)**2)) for k,(lo,la) in targets.items()}
    h=load_fields(a.probe/'bay',epoch('2026-11-21T00:00:00Z'),epoch('2026-12-05T00:00:00Z'),False);times=np.array(sorted(h));out={'selection':'User named Chipps,Richmond,GoldenGate; nearest triangle centroid fixed before this diagnostic. Geometry connectivity is not an advective flushing guarantee. Eulerian means do not integrate trajectories.','coast_join_box':[float(lon[nodes].min()),float(lat[nodes].min()),float(lon[nodes].max()),float(lat[nodes].max())],'triangles':len(tri),'mouth_inside_triangles':int(gate.sum()),'probes':{}}
    connected={k:[] for k in targets};raws={};pubs={}
    for t in times:
        wet=np.min(depth[tri]+h[t]['level'][tri],axis=1)>.1;keep=wet[rr]&wet[cc];mat=csr_matrix((np.ones(keep.sum()),(rr[keep],cc[keep])),shape=(len(tri),len(tri)));_,lab=connected_components(mat,directed=False)
        for k,s in source.items():connected[k].append(bool(wet[s] and np.any(wet[coast]&(lab[coast]==lab[s]))))
        stamp=dt.datetime.fromtimestamp(t,dt.timezone.utc).strftime('%Y%m%dT%H%MZ.npz');rp=a.probe/'raw-bay'/stamp
        if rp.exists():raws[t]=dict(np.load(rp))
        pubs[t]=h[t]
    for k,s in source.items():
        row={'triangle':s,'centroid_lon_lat':[float(centlon[s]),float(centlat[s])],'inside_physical_GoldenGate':bool(gate[s]),'depth_nodes_m':depth[tri[s]].tolist(),
             'fully_wet_path_to_coast_hours':sum(connected[k]),'total_hours':len(times),'periods':{}}
        for days in [1,3,7,14]:
            ts=times[times<=times[0]+days*86400];ts=np.array([t for t in ts if t in raws]);metrics={}
            if len(ts)<2 or np.any(np.diff(ts)!=3600):raise ValueError('Incomplete raw hourly support; no gap bridging')
            for branch,data in [('raw_remapped',raws),('published',pubs)]:
                u=np.array([data[t]['u'][tri[s]].mean() for t in ts]);v=np.array([data[t]['v'][tri[s]].mean() for t in ts]);duration=ts[-1]-ts[0]
                metrics[branch]={'mean_u_mps':float(np.trapezoid(u,ts)/duration),'mean_v_mps':float(np.trapezoid(v,ts)/duration),'speed_rms_mps':float(np.sqrt(np.mean(u*u+v*v))),'eastward_hour_fraction':float((u>0).mean())}
            row['periods'][str(days)]={'knots':len(ts),'covered_h':float((ts[-1]-ts[0])/3600),'branches':metrics}
        out['probes'][k]=row
    a.out.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))


if __name__=='__main__':main()

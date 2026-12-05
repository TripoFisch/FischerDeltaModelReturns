"""Inventory bin diagnostics using immutable publication's geographic labels."""
import argparse,datetime as dt,json
from pathlib import Path
import numpy as np
from run import epoch,load_fields,plane
from model import wet_integrals

def main():
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    pub=a.input/'bay_publication';g=json.loads((pub/'geometry/bay.json').read_text());m=plane(g);of=np.array(list(g['mouth']['bays']['of']));inside=np.array(list(g['mouth']['inside']))=='1'
    masks={'inside_GoldenGate':inside,'outside_GoldenGate':~inside,'NorthBay':np.isin(of,['3','4'])}
    masks.update({name:of==str(i+1) for i,name in enumerate(g['mouth']['bays']['names'])})
    plan={'frozen_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'regions':'Existing published mouth andbays masks, unchanged. NorthBay isexistingSanPablo+Suisunlabels3+4. Regiondecomposition additional diagnostic before its values are read; previous whole-mesh outputs already known.'}
    (a.out.parent/'regional-inventory-plan.json').write_text(json.dumps(plan,indent=2)+'\n');out={}
    for name,s in [('storm_nov26','2026-11-26T00:00:00Z'),('recent_dec02','2026-12-02T00:00:00Z')]:
        st=epoch(s);hh=load_fields(pub/'bay',st,st+172800);rows={k:[] for k in masks}
        for t in np.arange(st,st+172801,3600):
            d=hh[t];v,_=wet_integrals(m.x,m.y,m.tri,m.depth+d['level'],np.ones(len(m.x)))
            vals={}
            for field in ['salinity','temperature']:
                _,new=wet_integrals(m.x,m.y,m.tri,m.depth+d['level'],d[field]);_,old=wet_integrals(m.x,m.y,m.tri,m.depth+d['level'],d[field+'_source']);vals[field]=new-old
            for k,mask in masks.items():rows[k].append({'volume_m3':float(v[mask].sum()),**{f+'_inventory_increment':float(z[mask].sum()) for f,z in vals.items()}})
        out[name]={}
        for k,rr in rows.items():
            vol=np.array([x['volume_m3'] for x in rr]);out[name][k]={'triangles':int(masks[k].sum()),'mean_volume_m3':float(vol.mean())}
            for f in vals:
                q=np.array([x[f+'_inventory_increment'] for x in rr]);out[name][k][f]={'mean_inventory_increment':float(q.mean()),'mean_volume_normalized_offset':float(np.mean(q/vol)),'inventory_increment_change':float(q[-1]-q[0])}
    a.out.write_text(json.dumps({'plan':plan,'scope':'Instantaneous before/after station-plus-seam scalar modification on fixed published water; no constituent transport closure, density feedback or claim that correction worsens observed skill. Salinity PSU*m3,temperaturedegreeC*m3 proxies only.','windows':out},indent=2)+'\n');print('Regional inventories complete')

if __name__=='__main__':main()

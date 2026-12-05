"""Paired water/scalar boundary proxies; never a mass-salt or heat ledger."""
import argparse,json
from pathlib import Path
import numpy as np
from fdmr_plugins.fvcom.flux import edge_flux,edge_normals
from fdmr_plugins.fvcom.mesh import boundary_edges
from run import epoch,load_fields,plane
from model import signed_integrals,wet_integrals


def main():
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    pub=a.input/'bay_publication';g=json.loads((pub/'geometry/bay.json').read_text());m=plane(g);edges=boundary_edges(m.tri);en=edge_normals(m,edges)
    owned={tuple(sorted(e)):k for k,v in g['edges'].items() for e in v};group=np.array([owned.get(tuple(sorted(e)),'shore') for e in edges]);out={}
    for name,s in [('storm_nov26','2026-11-26T00:00:00Z'),('recent_dec02','2026-12-02T00:00:00Z')]:
        start=epoch(s);tt=np.arange(start,start+172801,3600);hh=load_fields(pub/'bay',tt[0],tt[-1]);panels={}
        for field in ['salinity','temperature']:
            flux={'before_quality':[],'published':[]};inventory={k:[] for k in flux}
            for t in tt:
                d=hh[t];q=edge_flux(m,en,d['u'],d['v'],d['level'])
                for branch,key in [('before_quality',field+'_source'),('published',field)]:
                    c=d[key];flux[branch].append(q*(c[edges[:,0]]+c[edges[:,1]])/2)
                    _,v=wet_integrals(m.x,m.y,m.tri,m.depth+d['level'],c);inventory[branch].append(float(v.sum()))
            panels[field]={}
            for branch in flux:
                f=np.array(flux[branch]);panels[field][branch]={'inventories':inventory[branch],'boundary':{}}
                for k,mask in {'all':np.ones(len(edges),bool),**{k:group==k for k in sorted(set(group))}}.items():
                    panels[field][branch]['boundary'][k]=signed_integrals(tt,f[:,mask])
                b=panels[field][branch]['boundary']['all'];b['inventory_change_plus_outward_proxy']=inventory[branch][-1]-inventory[branch][0]+b['net_outward']
            before=np.array(inventory['before_quality']);after=np.array(inventory['published']);panels[field]['added_inventory_proxy']={'initial':float(after[0]-before[0]),'final':float(after[-1]-before[-1]),'change_during_window':float((after[-1]-before[-1])-(after[0]-before[0])),'mean':float(np.mean(after-before))}
        out[name]=panels
    a.out.write_text(json.dumps({'scope':'Bay published current and level held identical between branches; before_quality is published source scalar, after is station-plus-seam corrected scalar. Boundary proxy is midpoint Q times local midpoint concentration, not a constituent transport scheme or donor flux; outward positive. Integrates piecewise-linear product samples over49hourknots. These PSU*m3 anddegreeC*m3 values are not kg salt/heat. No compensating partner inventory change, density feedback, bed/storage/source budget is asserted.','windows':out},indent=2)+'\n')
    print('Completed both fixed constituent diagnostic windows')


if __name__=='__main__':main()

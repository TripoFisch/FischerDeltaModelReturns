"""Freeze a live-field tracer replay; run on a read-only copied publication.

The user gave Chipps Island and the slider start, not precise coordinates.
Use the nearest wet mesh triangle to the declared point, and 500 m inside
the Sacramento join. These are location-bounded reproductions, not the
unavailable exact browser click. No observation fitting is performed.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
import numpy as np

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('publication',type=Path); ap.add_argument('output',type=Path)
    args=ap.parse_args(); p=args.publication; out=args.output
    out.mkdir(parents=True,exist_ok=False)
    index=json.loads((p/'index.json').read_text())
    geo={k:json.loads((p/'geometry'/f'{k}.json').read_text()) for k in ['delta','canals','bay','coast']}
    times=[int(datetime(2026,11,21,h,tzinfo=timezone.utc).timestamp()) for h in [0,6,12,18]]
    files=set(); networks=[]; meshes=[]
    def days(reach,suffix=''):
        paths=[p/reach/f'2026-{date}{suffix}.fdf' for date in [*[f'11-{d:02}' for d in range(21,31)],*[f'12-{d:02}' for d in range(1,6)]]]
        for path in paths:
            if not path.is_file(): raise ValueError(f'missing field {path}')
            files.add(path)
        return list(map(str,paths))
    for name in ['delta','canals']:
        g=geo[name]; ni={n['id']:i for i,n in enumerate(g['nodes'])}; pi={n['id']:i for i,n in enumerate(g.get('pools',[]))}
        hs=[h for h in index['handoffs'] if h['from']==name and h['to'] in ['bay','coast']]
        networks.append(dict(id=name,canal=name=='canals', topology=dict(up=[ni[e['up']] for e in g['elements']],down=[ni[e['down']] for e in g['elements']],length=[e['end_m'] for e in g['elements']],nodes=len(ni),sea=[i for i,n in enumerate(g['nodes']) if n.get('kind')=='stage_boundary'],pools=len(pi),link_pool=[pi[l['pool']] for l in g.get('links',[])],link_node=[ni[l['node']] for l in g.get('links',[])]), channels=days(name), nodes=days(name,'.nodes'),links=days(name,'.links') if g.get('links') else [],widths=[e['width_m'] for e in g['elements']],owned=[c for h in hs for c in h.get('owned',[])],cuts=[dict(c,to=h['to']) for h in hs for c in h.get('cuts',[])],junctions=[dict(j,to=h['to']) for h in hs for j in h.get('junctions',[])],outlets=[]))
    for h in index['handoffs']:
        if h['from']!='delta' or h['to']!='canals':continue
        g=geo['delta']; ni={n['id']:i for i,n in enumerate(g['nodes'])}; pi={n['id']:i for i,n in enumerate(g.get('pools',[]))}; to={n['id']:i for i,n in enumerate(geo['canals']['nodes'])}
        exports={e['name']:ni[e['node']] if 'node' in e else len(ni)+pi[e['pool']] for e in g.get('exports',[])}
        networks[0]['outlets']=[dict(at=exports[o['export']],to='canals',node=to[o['node']]) for o in h['outlets']]
    for name in ['bay','coast']:
        g=geo[name]; joins=[k for k in g['edges'] if k!='open']
        meshes.append(dict(id=name,geometry=g,days=days(name),open=g['edges'].get('open',[]),handoff=[[*e,k] for k,to in enumerate(joins) for e in g['edges'][to]],handoff_to=joins))
    b=geo['bay']; tri=np.array(b['triangles']); lon=np.array(b['lon'])[tri].mean(axis=1);lat=np.array(b['lat'])[tri].mean(axis=1)
    depth=np.array(b['depth_m'])[tri].mean(axis=1)
    target=(-121.915,38.052)
    distance=np.hypot((lon-target[0])*np.cos(np.deg2rad(target[1])),lat-target[1])*111195
    distance[depth<2]=np.inf; j=int(distance.argmin())
    bay_release=dict(kind='mesh',reach='bay',x=float(np.array(b['x'])[tri[j]].mean()),y=float(np.array(b['y'])[tri[j]].mean()),lon=float(lon[j]),lat=float(lat[j]),triangle=j,off_requested_m=float(distance[j]),requested_lon_lat=target)
    # Sacramento shipping-channel cut: easternmost channel crossing north of38.05.
    cuts=[c for c in networks[0]['cuts'] if c.get('lon',0)>-121.9 and 38.05<c.get('lat',0)<38.1]
    if len(cuts)!=2: print('candidate Sacramento cuts',[(c['element'],c.get('lon'),c.get('lat')) for c in cuts])
    c=max(cuts,key=lambda c:c['lon']);length=networks[0]['topology']['length'][c['element']]
    x=c['at']*length; own_length=x if c['inside']=='down' else length-x
    offset=min(500,0.5*own_length);x+=-offset if c['inside']=='down' else offset
    delta_release=dict(kind='network',reach='delta',element=c['element'],channel_id=geo['delta']['elements'][c['element']]['id'],x=x,offset_inside_m=offset,cut=c)
    plan=dict(frozen_utc=datetime.now(timezone.utc).isoformat(),publication=str(p),publication_index_sha256=sha(p/'index.json'),archive_sha256='a3b79239e219141046db557659a4ecf4bef3910433f978741d071517ba7a4c1f',releases={'chipps':bay_release,'delta':delta_release},start_times=times,horizon_h=336,parcels=4096,modes=['published','advection_only'],limitations=['Exact browser click unavailable; declared nearest deep-water triangle and Sacramento cut site.','Historical replay of currently published fields, not an as-issued forecast.','River sources are held in network forcing; upstream river tracer return is not supported by viewer either.','Native engine source36d350b compared with live publication sourcee8b6189; routing-source diff must be audited.'],input_files=[dict(path=str(f.relative_to(p)),size=f.stat().st_size,sha256=sha(f)) for f in sorted(files)])
    (out/'plan.json').write_text(json.dumps(plan,indent=2)+'\n')
    for site,release in plan['releases'].items():
      for hour,t in zip([0,6,12,18],times):
       for mode in plan['modes']:
        spec=dict(start=t,end=t+336*3600,seed=2027,parcels=4096,network_dispersion=50 if mode=='published' else 0,mesh_diffusivity=1.1 if mode=='published' else 0,node_diffusivity=mode=='published',storage=True,networks=networks,meshes=meshes,release=release,plan_sha256=sha(out/'plan.json'))
        (out/f'{site}-{hour:02}-{mode}.json').write_text(json.dumps(spec,separators=(',',':'))+'\n')
    print(json.dumps({'releases':plan['releases'],'files':len(files),'plan_sha256':sha(out/'plan.json')}))

if __name__=='__main__':main()

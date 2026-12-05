"""Freeze locations and operator-only protocol before any fine/coarse comparison."""
from pathlib import Path
from datetime import datetime, timezone
import json, hashlib
import numpy as np
root=Path(__file__).parent
g=np.load(root/'geometry.npz'); o=np.load(root/'ownership.npz')
ids=np.flatnonzero(o['bay_triangle']>=0)
t=1795618800
ti=int(np.flatnonzero(o['t']==t)[0])
request={'time':t,'points':[]}
for i in ids:
    tr=int(o['bay_triangle'][i]); nodes=g['bay_used'][g['bay_serialized_triangles'][tr]]
    request['points'].append({'radar_flat_id':int(i),'lon':float(o['lon'][i]),'lat':float(o['lat'][i]),'xy':o['bay_xy'][i].tolist(),'bay_triangle':tr,'source_coarse_nodes':nodes.tolist(),'barycentric_weight':o['bay_weight'][i].tolist(),'inside_gate':bool(g['bay_inside_gate'][tr]),'radar_finite_at_hour':bool(o['radar_finite'][ti,i]),'serialized_depth':g['bay_serialized_depth_m'][g['bay_serialized_triangles'][tr]].tolist()})
request_bytes=(json.dumps(request,separators=(',',':'),allow_nan=False)+'\n').encode()
(root/'one-hour-remap-request.json').write_bytes(request_bytes)
plan={'created_utc':datetime.now(timezone.utc).isoformat(),'status':'frozen before any fine/coarse velocity calculation','hour_utc':'2026-11-25T15:00:00Z','hour_selection':'Only already inspected complete retained source template, chosen before this remapping comparison; not selected by score.','request_sha256':hashlib.sha256(request_bytes).hexdigest(),'request_points':len(ids),'inputs':{f:hashlib.sha256((root/f).read_bytes()).hexdigest() for f in ['geometry.npz','ownership.npz']},'template_sha256':'135accdc4e8543882c4ebc2dd41f0081b66775dfaa12424178d079f4d146b89c','mesh_sha256':'2b1a85e4d5fc3963268c90395bd6a7ae5a9e087c7134026bdaffa2b3ef4749ad','cache_sha256':'fb1374019478c8b79f6b1cc750998eb7435094402ed7c38c887a1b0be5577730','location_contract':'All 420 existing Bay-contained radar grid locations, exactly prior physical lon/lat and fitted XY, source bay_used/triangle mappings and barycentric weights. Report both all points and preexisting finite-radar-at-this-hour subset; no actual observation values used.','fine_location':'Exhaustive source triangle bounding-box containment then direct barycentric test >=-1e-10, lowest original face ID if shared edge; no nearest/extrapolation/nodal velocity reconstruction. Report all absent or dry faces explicitly.','views':'Source face top-layer (original layer0), source face nominal2m (physical-metre overlap, whole top layer if thicker), existing raw coarse nominal2m barycentrically sampled from matching cached u_views/v_views. Native face values remain face-constant, not inferred nodal values.','wet':'Fine face mean h+zeta>=0.1m and all existing serialized coarse triangle node h+zeta>=0.1m; report each rejected point, use common eligible support.','panels':['all_Bay','near_Gate','near_Gate_inside','near_Gate_outside'],'near_Gate_box_south_north_west_east':[37.72,37.90,-122.65,-122.40],'metrics':['vector RMS, mean vector difference, median/p95/max vector difference coarse2m-minus-fine2m (remapping)','same difference fine2m-minus-fineTop (vertical operator)','same difference coarse2m-minus-fineTop (combined descriptive difference)'],'limits':'One-hour operator diagnosis, not observations error/validation/forecast score, no scale/lag/rotation fitting, no production changes, no change to frozen Bay contest or candidate admission.','resources':'Read-only two short source-template probes; numerical threads1, no persistent jobs or writes on CT705.'}
(root/'one-hour-remap-plan.json').write_text(json.dumps(plan,indent=2)+'\n')
print(json.dumps({'request_sha256':plan['request_sha256'],'points':len(ids),'plan_sha256':hashlib.sha256((root/'one-hour-remap-plan.json').read_bytes()).hexdigest()}))

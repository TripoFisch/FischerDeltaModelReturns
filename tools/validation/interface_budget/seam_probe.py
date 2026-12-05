"""Post-report diagnostic of the southern offshore plume edge; no fitting."""
import argparse,datetime as dt,json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from run import epoch,load_fields,plane
from fdmr_plugins.fvcom.flux import edge_flux,edge_normals

def main():
    p=argparse.ArgumentParser();p.add_argument('--probe',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    gb=json.loads((a.probe/'geometry/bay.json').read_text());gc=json.loads((a.probe/'geometry/coast.json').read_text());mb,mc=plane(gb),plane(gc)
    be=np.array(gb['edges']['coast']);ce=np.array(gc['edges']['bay']);bn=np.unique(be);cn=np.unique(ce)
    distance,j=cKDTree(np.c_[mc.x[cn],mc.y[cn]]).query(np.c_[mb.x[bn],mb.y[bn]]);nodes=cn[j]
    st=epoch('2026-12-04T12:00:00Z');end=st+7200;bh=load_fields(a.probe/'bay',st,end,False);ch=load_fields(a.probe/'coast',st,end,False)
    south=(np.array(gb['lat'])[bn]>=37.64)&(np.array(gb['lat'])[bn]<=37.74)&(np.array(gb['lon'])[bn]>-122.65)
    out={'declared_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'trigger':'User screenshot at Dec4 about05PST shows sharp diagonal westDalyCity/Pacifica; coordinates not georeferenced. Fixed check Dec4 12/13/14UTC andexistingjoinpoints lat37.64..37.74 lon>−122.65. This post-report diagnostic tests seam proximity and pairedcurrents, not fieldtruth.','node_pairs':len(bn),'exact_shared_within_0_2m':int((distance<=.2).sum()),'maximum_nearest_join_node_distance_m':float(distance.max()),'join_edges_lon_lat':[[[gb['lon'][i],gb['lat'][i]] for i in e] for e in be], 'hours':[]}
    for t in sorted(set(bh)&set(ch)):
        b,c=bh[t],ch[t];du=c['u'][nodes]-b['u'][bn];dv=c['v'][nodes]-b['v'][bn];delta=np.hypot(du,dv);paired=(distance<=.2);mask=paired&south
        row={'t':t,'shared_surface_carried_vector_jump_rms_mps':float(np.sqrt(np.mean(delta[paired]**2))),'shared_vector_jump_max_mps':float(delta[paired].max()),'south_points':[]}
        row['bay_outward_q_m3s']=float(edge_flux(mb,edge_normals(mb,be),b['u'],b['v'],b['level']).sum());row['coast_inward_q_m3s']=float(-edge_flux(mc,edge_normals(mc,ce),c['u'],c['v'],c['level']).sum())
        for k in np.where(mask)[0]:
            bi,ci=int(bn[k]),int(nodes[k]);row['south_points'].append({'bay_node':bi,'coast_node':ci,'lon':gb['lon'][bi],'lat':gb['lat'][bi], 'bay_u_v_mps':[float(b['u'][bi]),float(b['v'][bi])],'coast_u_v_mps':[float(c['u'][ci]),float(c['v'][ci])],'vector_jump_mps':float(delta[k]),'bay_depth_m':float(mb.depth[bi]+b['level'][bi]),'coast_depth_m':float(mc.depth[ci]+c['level'][ci])})
        out['hours'].append(row)
    a.out.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'shared':out['exact_shared_within_0_2m'],'hours':[{'t':r['t'],'max':r['shared_vector_jump_max_mps'],'south':r['south_points']} for r in out['hours']]}))

if __name__=='__main__':main()

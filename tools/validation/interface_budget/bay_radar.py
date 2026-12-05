"""Same-support fixed-window Bay raw/published radar comparison."""
import argparse,datetime as dt,json
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from run import epoch,load_fields
from coast import views,radar_check

def main():
    p=argparse.ArgumentParser();p.add_argument('--input',type=Path,required=True);p.add_argument('--probe',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    pub=a.input/'bay_publication';g=json.loads((pub/'geometry/bay.json').read_text());m=SimpleNamespace(lon=np.array(g['lon']),lat=np.array(g['lat']));r=dict(np.load(a.input/'bay/hfradar_ucsdHfrW2.npz'));out={}
    for name,s in [('storm_nov26','2026-11-26T00:00:00Z'),('recent_dec02','2026-12-02T00:00:00Z')]:
        start=epoch(s);end=start+172800;tt=np.arange(start,end+1,3600);raw={t:dict(np.load(a.probe/'raw-bay'/dt.datetime.fromtimestamp(t,dt.timezone.utc).strftime('%Y%m%dT%H%MZ.npz'))) for t in tt}
        published=views(pub/'bay',start,end,load_fields(pub/'bay',start,end,False))
        branches={'raw_surface2m':(raw,'u_views','v_views',0),'published_surface2m':(published,'u_views','v_views',0),'raw_depthmean':(raw,'u','v',None),'published_depthmean':(published,'u','v',None)}
        out[name]=radar_check(r,m,raw,branches,start,end)
    a.out.write_text(json.dumps({'scope':'Same frozen49hourwindows,50%radarcoverage,2kmnearestmesh andcommon finite mask across all4branches. Region boxes are frozen coast boxes; no claim of NorthBay/insideestuary radar coverage or independent temporal forecastskill.','windows':out},indent=2)+'\n');print('Bay radar completed')

if __name__=='__main__':main()

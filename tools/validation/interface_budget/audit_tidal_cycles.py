"""Post-report phase/seed and high-water-cycle diagnostic; no physics changes."""
import argparse,datetime as dt,json
from pathlib import Path
import numpy as np
from scipy.signal import find_peaks
import fdmr_py

def main():
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('probe',type=Path);a=p.parse_args();g=json.loads((a.probe/'geometry/bay.json').read_text());nodes=g['triangles'][7168];levels={}
    for f in sorted((a.probe/'bay').glob('*.fdf')):
        if f.name.count('.')>1:continue
        _,_,n,_,steps,t0,step,fields=fdmr_py.read_field_file(str(f));field=next(v for k,_,v in fields if k=='level');vals=np.array(field).reshape(steps,n)[:,nodes].mean(axis=1)
        levels.update({t0+i*step:float(v) for i,v in enumerate(vals)})
    ts=np.array(sorted(levels));z=np.array([levels[t] for t in ts]);pk,_=find_peaks(z,distance=8,prominence=.05);peaks=ts[pk]
    out={'method_declared_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'method':'Post-report diagnostic, after main replay outcomes: existing deepRichmond triangle7168 modellevel, strict local maxima withdistance8h,prominence0.05m; keep consecutive closed highwater pairs10–15h. Hourly modellevel sampling and integer-hour tracer outputs; not observed tide peaks. No parameters or trajectories changed. Same age7days for all24phase/seed/candidate cases.','warning':'Current outside fraction and ever-exited fraction are distinct. No permanentexport probability follows; outermodel loss cannot represent later return. ThreeRNGseeds measure numerical variability only.','peak_times_utc_seconds':peaks.tolist(),'cases':[]}
    for f in sorted((a.root/'results-mc-f7').glob('*.jsonl')):
        rows=[json.loads(s) for s in f.read_text().splitlines()];r7=next(r for r in rows if r['hours']==168);bytime={int(r['t']):r for r in rows};origin=rows[0]['t']-rows[0]['hours']*3600
        def outside(r):return (r['meshes'][0]['in_water']-r['meshes'][0]['inside_mouth']+r['meshes'][1]['in_water']+r['mesh_to_sea'])/r['released']
        cycles=[]
        for left,right in zip(peaks[:-1],peaks[1:]):
            if left<origin or right>origin+168*3600 or left not in bytime or right not in bytime or not 10*3600<=right-left<=15*3600:continue
            cycles.append({'start':int(left),'end':int(right),'outside_start':outside(bytime[left]),'outside_end':outside(bytime[right]),'net_outside_change':outside(bytime[right])-outside(bytime[left])})
        gg=r7['golden_gate'];out['cases'].append({'file':f.name,'candidate':'raw_uv' if f.name.startswith('raw_uv') else 'published','phase_hour':int(f.stem.split('-')[1]),'seed':int(f.stem.split('-')[2]),'released':r7['released'],'day7_current_outside':outside(r7),'day7_ever_exited':gg['ever_exited']/r7['released'],'day7_ever_returned':gg['ever_returned']/r7['released'],'day7_suisun_carquinez_now':gg['now_suisun_carquinez']/r7['released'],'day7_suisun_carquinez_ever':gg['ever_suisun_carquinez']/r7['released'],'day7_delta_water':r7['networks'][0]['in_water']/r7['released'],'cycles':cycles})
    out['summary']={}
    for candidate in ['published','raw_uv']:
        rows=[r for r in out['cases'] if r['candidate']==candidate];summary={}
        for key in ['day7_current_outside','day7_ever_exited','day7_ever_returned','day7_suisun_carquinez_now','day7_suisun_carquinez_ever','day7_delta_water']:
            v=np.array([r[key] for r in rows]);summary[key]={'min':float(v.min()),'max':float(v.max()),'mean':float(v.mean())}
        summary['phase_mean_current_outside']={str(phase):float(np.mean([r['day7_current_outside'] for r in rows if r['phase_hour']==phase])) for phase in [0,6,12,18]}
        changes=[c['net_outside_change'] for r in rows for c in r['cycles']];summary['highwater_cycle_net_outside_change']={'pairs':len(changes),'min':min(changes),'max':max(changes),'mean':float(np.mean(changes)),'positive':sum(x>0 for x in changes),'negative':sum(x<0 for x in changes),'zero':sum(x==0 for x in changes)};out['summary'][candidate]=summary
    print(json.dumps(out,indent=2))

if __name__=='__main__':main()

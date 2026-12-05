"""Summarize every declared tracer case; no tuning or case selection."""
from __future__ import annotations
import argparse
import csv
import json
from pathlib import Path
import numpy as np

def read(p):
    return [json.loads(s) for s in p.read_text().splitlines()]

def outside(r):
    bay,coast=r['meshes']
    return bay['in_water']-bay['inside_mouth']+coast['in_water']+r['mesh_to_sea']

def main():
    ap=argparse.ArgumentParser();ap.add_argument('root',type=Path);ap.add_argument('out',type=Path);a=ap.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    groups={d.name:{p.stem:read(p) for p in sorted(d.glob('*.jsonl'))} for d in sorted(a.root.glob('results*')) if d.is_dir()}
    checks=0; residual=0.;cases=[];selected=[]
    for group,rs in groups.items():
      for name,rows in rs.items():
        assert rows
        for r in rows:
            expected=r['in_water']+r['canal_in_water']+r['canal_exported']+r['network_to_sea']+r['mesh_to_sea']+r['exported']+r['diverted']+r['lost_at_join']+r['unsupported_at_join']
            residual=max(residual,abs(expected-r['released']))
            assert abs(expected-r['released'])<1e-7 and abs(expected-r['accounted'])<1e-7
            assert all(r[k]>=-1e-9 for k in ['in_water','lost_at_join','diverted','mesh_to_sea'])
            if r.get('golden_gate'):
                g=r['golden_gate'];assert 0<=g['ever_returned']<=g['ever_exited']<=4096
                assert g['exit_crossings']-g['return_crossings']==round(outside(r))
                assert outside(r)<=g['ever_exited']+1e-9
            checks+=1
            if r['hours'] in [24,72,96,120,168,336] or r is rows[-1]:
                selected.append(dict(group=group,case=name,hours=r['hours'],outside_pct=100*outside(r)/4096 if 'inside_mouth' in r['meshes'][0] else None,delta_pct=100*r['networks'][0]['in_water']/4096,bay_pct=100*r['meshes'][0]['in_water']/4096,coast_pct=100*r['meshes'][1]['in_water']/4096,lost=r['lost_at_join'],**{k:v for k,v in (r.get('golden_gate') or {}).items() if k!='sample_s'}))
        cases.append(dict(group=group,case=name,rows=len(rows),end_h=rows[-1]['hours'],lost=rows[-1]['lost_at_join']))
    parity=[]
    for oldgroup,old,new in [('results-f3','chipps-00','baseline-chipps'),('results-f3','gate_inside-00','baseline-gate'),('results-deep-f5','published-00','baseline-deep')]:
        oldrows=groups[oldgroup][old];newrows=groups['results-fixed-f6'][new]
        assert len(oldrows)==len(newrows)
        for x,y in zip(oldrows,newrows):
            yy={k:v for k,v in y.items() if k!='golden_gate'}
            assert x==yy,(oldgroup,old,x['hours'])
        parity.append(dict(reference=f'{oldgroup}/{old}',tracked=new,exact=True))
    fixed=[]
    for name,rows in groups['results-f2'].items():
        final=groups['results-fixed-f6']['fixed-'+name][-1]
        assert final['hours']==336 and final['lost_at_join']==0 and final['unsupported_at_join']==0
        fixed.append(dict(case=name,before_lost=rows[-1]['lost_at_join'],after_lost=final['lost_at_join']))
    mc=groups['results-mc-f7'];panels=[]
    for phase in [0,6,12,18]:
      for mode in ['published','raw_uv']:
       for hour in [24,72,96,120,168]:
        rows=[mc[f'{mode}-{phase:02}-{seed}'][hour-1] for seed in [2027,2028,2029]]
        metrics={}
        for field in ['outside','ever_exited','ever_returned','ever_san_pablo','ever_suisun_carquinez','now_suisun_carquinez']:
            vals=np.array([outside(r) if field=='outside' else r['golden_gate'][field] for r in rows])*100/4096
            metrics[field]=dict(mean=float(vals.mean()),min=float(vals.min()),max=float(vals.max()),sample_sd=float(vals.std(ddof=1)))
        panels.append(dict(phase_utc=phase,mode=mode,hours=hour,percent=metrics))
    summary=dict(case_count=len(cases),hourly_rows_checked=checks,max_mass_residual_kg=residual,tagged_control_parity=parity,join_fix=fixed,monte_carlo=panels,cases=cases,interpretation='Historical conditional trajectory experiments on fixed published fields. Raw-u/v is an attribution counterfactual, not a standalone source-model forecast. Each parcel carries1kg; public percentages are unit-invariant. GoldenGate departures sampled every300s; brief crossings may be missed. Current outside fraction is not permanent removal. Upstream masks are regions, not exactMartinez station arrivals.')
    (a.out/'results.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
    keys=list(dict.fromkeys(k for row in selected for k in row))
    with (a.out/'selected-times.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(selected)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(2,2,figsize=(12,8),sharex=True,sharey=True)
    for ax,phase in zip(axes.flat,[0,6,12,18]):
      for mode,color in [('published','#0072B2'),('raw_uv','#D55E00')]:
       for metric,style in [('ever_exited','-'),('outside','--')]:
        vals=np.array([[outside(r) if metric=='outside' else r['golden_gate'][metric] for r in mc[f'{mode}-{phase:02}-{seed}'][:168]] for seed in [2027,2028,2029]])*100/4096
        x=np.arange(1,169)/24;label=f'{"Published" if mode=="published" else "Raw currents"}: {"ever outside" if metric=="ever_exited" else "outside now"}'
        ax.plot(x,vals.mean(axis=0),style,color=color,label=label,lw=1.6)
        ax.fill_between(x,vals.min(axis=0),vals.max(axis=0),color=color,alpha=.09)
      ax.set_title(f'November 21 release at {phase:02}:00 UTC');ax.grid(alpha=.2);ax.set_ylim(0,100);ax.set_xlim(0,7)
    for ax in axes[1]:ax.set_xlabel('Days after point release')
    for ax in axes[:,0]:ax.set_ylabel('Percent of released tracer')
    handles,labels=axes[0,0].get_legend_handles_labels();fig.legend(handles,labels,loc='lower center',ncol=2,frameon=False)
    fig.suptitle('Deep-water Richmond sensitivity: first escape and water still outside the Gate\nThree random seeds per case; shaded ranges are simulation sampling, not forecast uncertainty',fontsize=12)
    fig.tight_layout(rect=(0,.08,1,.93));fig.savefig(a.out/'golden-gate.png',dpi=170);plt.close(fig)
    print(json.dumps({'cases':len(cases),'rows':checks,'max_mass_residual':residual,'lost_before':sum(x['before_lost'] for x in fixed),'lost_after':sum(x['after_lost'] for x in fixed),'parity':parity}))

if __name__=='__main__':main()

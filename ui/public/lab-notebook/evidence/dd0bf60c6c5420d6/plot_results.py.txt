"""Scientific figures from frozen score receipts, without rerunning physics."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def main():
    p=argparse.ArgumentParser();p.add_argument('--radar',type=Path,required=True);p.add_argument('--gradient',type=Path,required=True);p.add_argument('--curves',type=Path,required=True);p.add_argument('--transport',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    r=json.loads(a.radar.read_text());g=json.loads(a.gradient.read_text());curves=json.loads(a.curves.read_text())
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    colors={'raw':'#9c755f','control':'#637785','E1':'#007f73'}
    fig,axes=plt.subplots(1,3,figsize=(16,5.6),layout='constrained')
    # Independent gradient receipt schema remains visible; no inferred metrics.
    ax=axes[0]
    for offset,branch in [(-.18,'control'),(.18,'E1')]:
        vals=[g['shared_edge_components'][branch][k]['rms'] for k in ['normal_jump_mps','tangent_jump_mps']]+[g['branches'][branch]['seam_vector_curvature_residual_mps']['rms']]
        ax.barh(np.arange(3)+offset,vals,height=.34,color=colors[branch],label='Existing' if branch=='control' else 'Edge candidate')
        for i,v in enumerate(vals):ax.text(v+.002,i+offset,f'{v:.4f}',va='center',fontsize=9)
    ax.set_yticks(range(3),['Normal jump','Tangential jump','Along-seam roughness']);ax.set_xlim(0,.158);ax.invert_yaxis();ax.set_xlabel('RMS (m/s); same 337 hours/geometry');ax.set_title('Better continuity, rougher boundary');ax.legend(fontsize=9,loc='upper center',bbox_to_anchor=(.5,-.13),ncol=2)
    regions=['all','Pacifica_HalfMoon','north_coast','outer_shelf'];blocks=['B1','B2','B3','B4_held','B5_held'];changes=[]
    for reg in regions:
        changes.append([100*(r['panels']['coast']['bary'][b][reg]['scores']['E1_surface2m']['vector_rmse_mps']/r['panels']['coast']['bary'][b][reg]['scores']['control_surface2m']['vector_rmse_mps']-1) for b in blocks])
    ax=axes[1];im=ax.imshow(changes,cmap='RdYlGn_r',vmin=-2,vmax=2,aspect='auto');ax.set_xticks(range(5),['Nov21–24','24–27','27–30','Nov30–Dec3','Dec3–5'],rotation=30,ha='right');ax.set_yticks(range(4),['All coast','Pacifica/Half Moon','North coast','Outer shelf']);ax.set_title('Same-support surface vector RMSE change')
    for i in range(4):
        for j in range(5):ax.text(j,i,f'{changes[i][j]:+.2f}%',ha='center',va='center',fontsize=9)
    fig.colorbar(im,ax=ax,label='% change; lower is better',shrink=.65)
    ax=axes[2];scores=r['panels']['coast']['bary_repeat_common']['all']['all']['scores'];keys=['raw_surface2m','control_surface2m','E1_surface2m','zero_current','observed_repeat24h'];vals=[scores[k]['vector_rmse_mps'] for k in keys]
    ax.bar(range(5),vals,color=['#9c755f','#637785','#007f73','#a8a8a8','#5566aa']);ax.set_xticks(range(5),['Raw WCOFS','Section control','Edge candidate','Zero current','Observed 24h'],rotation=35,ha='right');ax.set_ylim(0,.28);ax.set_ylabel('Vector RMSE (m/s)');ax.set_title('Offshore: simple controls still win\n182,723 pairs; separate 24h-common support',fontsize=11)
    for i,v in enumerate(vals):ax.text(i,v+.005,f'{v:.3f}',ha='center',fontsize=9)
    fig.suptitle('Coastal current experiment: a numerical improvement, small observation gains',fontsize=15)
    fig.supxlabel('Reused Nov 21–Dec 4 radar; upper ~1 m observations versus model 2 m view. WCOFS assimilation dependence. Near-Gate coastal panel has no support.',fontsize=9)
    fig.savefig(a.out/'current-comparison.png',dpi=160);plt.close(fig)
    fig,axes=plt.subplots(2,2,figsize=(12,9),layout='constrained')
    for site,title,row in [('richmond_deep','Deep Richmond',0),('gate_inside','Gate-inside',1)]:
        for col,metric in enumerate(['current_outside_gate','ever_returned']):
            ax=axes[row,col]
            for branch in ['raw','control','E1']:
                selected=[v for k,v in curves.items() if k.startswith(site+'-') and '-diffusive-' in k and k.endswith('-'+branch)]
                n=min(len(v['hours']) for v in selected)
                data=np.array([[q[metric]*100 for q in v['values'][:n]] for v in selected]);t=np.arange(1,n+1)/24
                ax.plot(t,data.mean(axis=0),label={'raw':'Raw coast (inconsistent seam)','control':'Existing section correction','E1':'Edge candidate'}[branch],color=colors[branch],lw=2)
                if branch=='E1':ax.fill_between(t,data.min(axis=0),data.max(axis=0),color=colors[branch],alpha=.13,label='Candidate phase/seed range')
            ax.set_title(title+(': currently outside Gate' if col==0 else ': ever exited and returned'));ax.set_xlabel('Days after release (common phase support)');ax.set_ylabel('% released mass');ax.set_xlim(0,13.25);ax.set_ylim(0,100);ax.grid(alpha=.2)
    axes[0,0].legend(fontsize=8,loc='upper left');fig.suptitle('Dye fate: coastal correction barely changes physical-Gate fractions',fontsize=15)
    fig.supxlabel('Four fixed phases × three seeds; 4,096 parcels each. Range is numerical variation, not a calibrated confidence interval. Ever-returned is cumulative, not current inside.',fontsize=9)
    fig.savefig(a.out/'dye-curves.png',dpi=160);plt.close(fig)
    if a.transport:
        q=json.loads(a.transport.read_text())['results'];fig,axes=plt.subplots(1,2,figsize=(12,5),layout='constrained')
        old=q['control'];new=q['E1'];ratios=[new['area_weighted_rms_divergence_Hu_mps']/old['area_weighted_rms_divergence_Hu_mps'],new['seam_divergence_Hu_mps']['rms']/old['seam_divergence_Hu_mps']['rms'],new['interior_divergence_Hu_mps']['rms']/old['interior_divergence_Hu_mps']['rms']]
        ax=axes[0];ax.barh(['Whole domain (area weighted)','83 seam triangles','Interior triangles'],ratios,color=['#c37246','#b54d3c','#71877f']);ax.axvline(1,color='black',lw=1);ax.set_xlim(0,1.7);ax.invert_yaxis();ax.set_xlabel('Candidate / control transport-divergence RMS')
        for i,v in enumerate(ratios):ax.text(v+.03,i,f'{100*(v-1):+.2f}%',va='center')
        ax=axes[1];values=[q['increment']['production_midpoint_boundary_m3s']['rms'],q['increment']['exact_P1_integrated_boundary_m3s']['rms']]
        ax.bar([0,1],values,color=['#637785','#b54d3c']);ax.set_xticks([0,1],['Production midpoint formula','Exact thickness × velocity']);ax.set_ylabel('RMS added global boundary transfer (m³/s)');ax.set_ylim(0,1500)
        for i,v in enumerate(values):ax.text(i,v+35,f'{v:,.4f}' if v<1 else f'{v:,.2f}',ha='center')
        fig.suptitle('E1 withheld: edge-flow matching does not ensure volume-consistent transport',fontsize=14)
        fig.supxlabel('Post-outcome diagnostic; original gates remain passed. Same water levels: no new storage compensation. Added flux is a branch difference, not total flow or an observed leak.',fontsize=9)
        fig.savefig(a.out/'transport-veto.png',dpi=160);plt.close(fig)


if __name__=='__main__':main()

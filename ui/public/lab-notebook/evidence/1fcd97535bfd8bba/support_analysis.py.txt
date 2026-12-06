"""Post hoc support explanation; never changes the untrimmed frozen scores."""
import argparse
import json
from pathlib import Path
import numpy as np
from heldout_score import load


if __name__ == '__main__':
    p=argparse.ArgumentParser();p.add_argument('results',type=Path);p.add_argument('output',type=Path)
    args=p.parse_args();args.output.mkdir(exist_ok=True,parents=True)
    meta,t,a=load(args.results/'stratified_lake-baseline')
    v=a['area_m2']*125
    c=np.divide(a['dye_kg'],v,out=np.full_like(v,2e-6),where=v>0)
    i=np.unravel_index(np.abs(c-2e-6).argmax(),c.shape)
    wet=a['area_m2']/500>=.01
    r={'classification':'post hoc raw support explanation; untrimmed reported maximum retained','worst':{
        'indices':list(map(int,i)),'time_s':float(t[i[0]]),'volume_m3':float(v[i]),
        'thickness_m':float(a['area_m2'][i]/500),'dye_kg':float(a['dye_kg'][i]),
        'expected_dye_kg':float(v[i]*2e-6),'concentration':float(c[i])},
        'max_inventory_error_kg':float(np.max(abs(a['dye_kg']-v*2e-6))),
        'wet_threshold_m':.01,'wet_concentration_max_error':float(np.max(abs(c[wet]-2e-6))),
        'velocity_max_ms':float(abs(a['u_ms']).max()),
        'level_change_max_m':float(abs(a['z_top_m']-a['z_top_m'][0]).max())}
    (args.output/'lake-concentration-support.json').write_text(json.dumps(r,indent=2)+'\n')
    meta,t,a=load(args.results/'wave_variable_exchange-equal')
    theta=2*np.pi*15/32
    omega=2*np.sqrt(9.81*40)*np.sin(theta/2)/125
    e=np.fft.fft(a['z_top_m'][:,:,0],axis=1)[:,15]/32
    u=np.fft.fft(a['u_ms'][:,:,0],axis=1)[:,15]/32
    v=-40*(1-np.exp(-1j*theta))/125*u
    amplitude=np.sqrt(abs(e)**2+abs(v/omega)**2)
    result={'classification':'post hoc modal amplitude accounting for prepredicted mode15; no added native case',
            'time_s':t.tolist(),'eta_and_eta_dot_amplitude_m':amplitude.tolist(),
            'initial_m':float(amplitude[0]),'final_m':float(amplitude[-1]),'max_m':float(amplitude.max())}
    (args.output/'variable-clock-mode15.json').write_text(json.dumps(result,indent=2)+'\n')

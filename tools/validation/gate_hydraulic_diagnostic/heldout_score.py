"""Fixed held-out same-clock comparisons, full failures and phase/amplitude."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np


def maximum(a):
    return float(np.max(np.abs(a),initial=0.))


def load(folder):
    meta=json.loads((folder/'metadata.json').read_text())
    state=np.genfromtxt(folder/'state.csv',delimiter=',',names=True)
    velocity=np.genfromtxt(folder/'velocity.csv',delimiter=',',names=True)
    times=np.unique(state['time_s']);nc,n=meta['cells'],meta['layers']
    nf=nc+1 if meta['kind']=='ports' else nc
    arrays={k:state[k].reshape(len(times),nc,n) for k in state.dtype.names if k not in ('time_s','cell','layer')}
    arrays.update({k:velocity[k].reshape(len(times),nf,n) for k in ('u_ms','q_m3s')})
    return meta,times,arrays


def wave_answer(meta,t,a,steps):
    nc,mode,dx=meta['cells'],meta['mode'],meta['dx_m']
    theta=2*np.pi*mode/nc;omega=2*np.sqrt(9.81*40)*np.sin(theta/2)/dx
    continuum=np.sqrt(9.81*40)*theta/dx
    eta=np.fft.fft(a['z_top_m'][:,:,0],axis=1)[:,mode]/nc
    vel=np.fft.fft(a['u_ms'][:,:,0],axis=1)[:,mode]/nc
    initial=eta[0];semiexact=initial*np.exp(-1j*omega*t);exact=initial*np.exp(-1j*continuum*t)
    oracle=[];e=initial;u=vel[0]
    oracle.append(e)
    for exchange in range(len(t)-1):
        for h in steps['h_s'][steps['exchange']==exchange]:
            u=u-h*9.81*(np.exp(1j*theta)-1)/dx*e
            e=e-h*40*(1-np.exp(-1j*theta))/dx*u
        oracle.append(e)
    oracle=np.asarray(oracle)
    valid=np.isfinite(oracle)
    all_modes=np.abs(np.fft.fft(a['z_top_m'][:,:,0],axis=1)[:,1:nc//2+1]/nc)
    def summary(ref):
        phase=np.angle(eta/ref)
        return {'complex_error_relative_initial_max':maximum((eta-ref)/abs(initial)),
                'phase_error_radians_max':maximum(phase),'final_phase_error_radians':float(phase[-1])}
    return {'mode':mode,'semidiscrete_omega_rads':float(omega),'continuum_omega_rads':float(continuum),
            'amplitude_ratio_min':float(np.min(abs(eta)/abs(initial))),
            'amplitude_ratio_max':float(np.max(abs(eta)/abs(initial))),
            'amplitude_ratio_final':float(abs(eta[-1])/abs(initial)),
            'semidiscrete':summary(semiexact),'continuum':summary(exact),
            'actual_schedule_linear_oracle_finite':bool(valid.all()),
            'actual_schedule_linear_oracle_relative_error_max':maximum((eta[valid]-oracle[valid])/abs(initial)),
            'linear_regime_departure':bool(maximum(a['z_top_m'])/40>0.001),
            'maximum_surface_perturbation_m':maximum(a['z_top_m']),
            'all_resolved_mode_amplitude_max_m':np.max(all_modes,axis=0).tolist(),
            'amplitude_all_modes_by_time_m':all_modes.tolist(),
            'largest_mode_by_time':(np.argmax(all_modes,axis=1)+1).tolist(),
            'amplitude_by_time':[{'time_s':float(tt),'ratio':float(abs(x)/abs(initial))} for tt,x in zip(t,eta)]}


def audit(folder):
    if (folder/'failure.json').is_file():return json.loads((folder/'failure.json').read_text())
    meta,t,a=load(folder)
    steps=np.genfromtxt(folder/'steps.csv',delimiter=',',names=True)
    dx=meta['dx_m']
    inventories=np.column_stack((a['area_m2'].sum(axis=(1,2))*dx,a['salt_psum3'].sum(axis=(1,2)),a['dye_kg'].sum(axis=(1,2))))
    expected=np.zeros((len(t)-1,3))
    if meta['kind']=='ports':
        ports=np.genfromtxt(folder/'ports.csv',delimiter=',',names=True)
        for j in range(len(t)-1):
            take=ports['exchange']==j
            expected[j]=[np.sum(ports[i][take]-ports[o][take]) for i,o in (('vin','vout'),('sin','sout'),('din','dout'))]
    residual=np.diff(inventories,axis=0)-expected
    scale=np.maximum(np.abs(inventories[:-1]),np.abs(inventories[1:]))
    allowed=1e-7+1e-10*scale
    vol=a['area_m2']*dx
    c=np.divide(a['dye_kg'],vol,out=np.full_like(vol,2e-6),where=vol>0)
    result={'status':'completed','finite':all(np.isfinite(x).all() for x in a.values()),
            'nonnegative':all(np.all(a[k]>=0) for k in ('area_m2','salt_psum3','dye_kg')),
            'budget_max_abs_V_S_D':np.max(abs(residual),axis=0).tolist(),
            'budget_pass':bool(np.all(abs(residual)<=allowed)),
            'constant_dye_max_error_kgm3':maximum(c-2e-6),'native_steps':len(steps),
            'maximum_h_s':float(steps['h_s'].max()),
            'cfl_limit_compliance':bool(np.all(steps['h_s']<=steps['cfl_limit_s']*(1+1e-14))),
            'final_time_s':float(t[-1]),'declared_horizon_complete':bool(t[-1]==meta['duration_s'])}
    if meta['kind']=='lake':
        result.update(velocity_max_ms=maximum(a['u_ms']),level_change_max_m=maximum(a['z_top_m']-a['z_top_m'][0]),
                      still_pass=bool(maximum(a['u_ms'])<=1e-10 and maximum(a['z_top_m']-a['z_top_m'][0])<=1e-9))
    if meta['kind'] in ('wave','variable_cfl'):
        result['known_wave']=wave_answer(meta,t,a,steps)
    fine=folder.parent/(meta['case']+'-fine')
    if fine.is_dir() and folder!=fine and (fine/'metadata.json').is_file():
        _,tf,af=load(fine)
        if not np.array_equal(t,tf):raise ValueError('fine reference clocks differ')
        result['same_clock_fine_comparison']={}
        for k in ('z_top_m','u_ms','area_m2'):
            difference=a[k]-af[k]
            result['same_clock_fine_comparison'][k]={'rms':float(np.sqrt(np.mean(difference**2))),'max':maximum(difference)}
        result['same_clock_fine_comparison']['wet_support_disagreements']=int(np.count_nonzero((a['area_m2']/meta['width_m']>=.01)!=(af['area_m2']/meta['width_m']>=.01)))
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('results',type=Path);p.add_argument('output',type=Path)
    args=p.parse_args()
    result={'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'classification':'synthetic held-out controls; numerical fine reference is not truth','cases':{}}
    for folder in sorted(args.results.iterdir()):
        if folder.is_dir():result['cases'][folder.name]=audit(folder)
    args.output.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')

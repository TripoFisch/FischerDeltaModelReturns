"""Independent read-only arithmetic audit; no producer imports or file writes."""
import hashlib,json,math,sys,tarfile
from pathlib import Path

UP={'11390500':1,'feather_below_yuba':1,'bear':1,'CDR':1,'RCS':-1,'FWB':-1,'BSL':1,'11425500':-1}
LOW={'11425500':1,'american':1,'11447650':-1}
REACHES=('wilkins_verona','verona_freeport','wilkins_freeport')
def sha(b):return hashlib.sha256(b).hexdigest()
def main(root):
    root=Path(root);r=json.loads((root/'evidence/run1/results.json').read_text());checks=0
    with tarfile.open(root/'analysis-source.tar.gz') as t:
        oldb=t.extractfile('prior/followup.json').read();mb=t.extractfile('prior/measurement.json').read()
        old=json.loads(oldb)['windows'];measure=json.loads(mb)['results']['windows']
        freeze=json.loads(t.extractfile('source/freeze.json').read())
        assert sha(oldb)==freeze['prior_files']['tools/validation/sacramento_budget_followup/evidence/run1/results.json']
        assert sha(mb)==freeze['prior_files']['tools/validation/river_measurement_audit/results_summary.json']
        assert sha(t.extractfile('source/plan.json').read())==freeze['plan_sha256']
    def close(a,b):
        nonlocal checks
        checks+=1
        if a is None or b is None:assert a is b;return
        assert math.isfinite(a) and math.isfinite(b) and abs(a-b)<=1e-7*max(1,abs(b)),(a,b)
    for name,w in r['windows'].items():
        o=old[name];m=measure[name];iv=o['covered_intervals_utc_seconds']
        assert w['covered_intervals_utc_seconds']==iv==m['covered_intervals_utc_seconds'];checks+=1
        assert w['mask_sha256']==sha(json.dumps(iv,separators=(',',':')).encode());checks+=1
        sec=sum(b-a for a,b in iv);close(w['hours']*3600,sec)
        vols=o['aggregation_cases']['linear']['boundary_volumes_m3']
        baseline={'wilkins_verona':sum(vols[k]*c for k,c in UP.items()),'verona_freeport':sum(vols[k]*c for k,c in LOW.items())}
        baseline['wilkins_freeport']=sum(baseline.values())
        for k,v in vols.items():close(w['observed_volume_m3'][k],v)
        for sc,c in w['cases'].items():
            orig=o['aggregation_cases']['linear']['storage_cases'][sc]['residual_m3'];shared=c['shared_internal_gauge']
            for reach in REACHES:
                close(c['original_residual_m3s'][reach],orig[reach]/sec)
                close(c['storage_change_m3'][reach],baseline[reach]-orig[reach])
            ext=orig[REACHES[0]]+orig[REACHES[1]]
            close(ext,orig[REACHES[2]])
            close(shared['verona_change_to_close_upper_m3'],orig[REACHES[0]])
            close(shared['verona_change_to_close_lower_m3'],-orig[REACHES[1]])
            close(shared['requirements_disagree_by_m3'],ext)
            close(shared['invariant_exterior_residual_m3s'],ext/sec)
            close(shared['lower_if_upper_requirement_applied_m3s'],ext/sec)
            close(shared['any_internal_change_max_absolute_reach_residual_lower_bound_m3s'],abs(ext)/(2*sec))
            assert shared['can_close_both_algebraically']==(abs(ext)<=1e-5);checks+=1
            for k,s in c['single_source'].items():
                delta=-orig[REACHES[0]]/UP[k];absolute=m['absolute_boundary_volume_m3'][k]
                close(s['required_source_change_m3'],delta);close(s['required_source_change_m3s'],delta/sec)
                close(s['required_change_over_signed_volume'],delta/vols[k] if vols[k] else None)
                close(s['required_change_over_absolute_volume'],delta/absolute if absolute else None)
                close(s['implied_source_mean_m3s'],(vols[k]+delta)/sec)
                signs=(UP[k],LOW.get(k,0),UP[k]+LOW.get(k,0))
                for reach,sign in zip(REACHES,signs):
                    close(s['signature'][reach],sign)
                    close(s['diagnostic_residual_after_requirement_m3s'][reach],(orig[reach]+sign*delta)/sec)
                close(s['lower_absolute_harm_m3s'],(abs(orig[REACHES[1]]+LOW.get(k,0)*delta)-abs(orig[REACHES[1]]))/sec)
                assert s['applied'] is False;checks+=1
            missing=c['missing_terms']
            close(missing['external_inflow_needed_m3'],-orig[REACHES[0]])
            close(missing['additional_storage_change_needed_m3'],orig[REACHES[0]])
            close(missing['internal_transfer_net_effect_m3'],0)
            assert missing['withdrawal_only_can_remove_negative_deficit']==(orig[REACHES[0]]>=0);checks+=1
    # Independently check every graph edge's conservation across adjacent cuts.
    for k,(a,b) in r['graph']['edges'].items():
        sets=({'sac_upper','feather_lower','bear_lower','colusa_lower','sutter_lower'},{'sac_lower'})
        computed=[]
        for nodes in (*sets,sets[0]|sets[1]):computed.append(int(b in nodes)-int(a in nodes))
        for reach,c in zip(REACHES,computed):close(r['graph']['cuts'][reach].get(k,0),c)
        close(computed[2],computed[0]+computed[1])
    print(json.dumps({'status':'pass','scalar_checks':checks,'windows':len(r['windows']),
        'method':'Independent explicit-boundary arithmetic and graph incidence, using immutable archived controls; no producer import or writes.',
        'results_sha256':sha((root/'evidence/run1/results.json').read_bytes()),'audit_sha256':sha(Path(__file__).read_bytes())},indent=2))

if __name__=='__main__':main(sys.argv[1] if len(sys.argv)>1 else Path(__file__).resolve().parent)

import json,pathlib,hashlib
p=pathlib.Path(__file__).resolve().parents[1]
r=json.loads((p/'comparison.json').read_text())
output={'status':r['status'],'counts':r['counts'],'errors':r['errors'],'paired_outcomes':[],'zero_dye_diagnostics':r['zero_dye_diagnostics'],'candidate_decisions':[]}
for pair in r['candidate_minus_baseline']:
 identity=pair['label'];cases={scheme:json.loads((p/'results'/scheme/identity/'results.json').read_text()) for scheme in ('DonorCell','LimitedLinearMinmod')}
 a,b=[cases[s]['summary'] for s in ('DonorCell','LimitedLinearMinmod')]
 row={'identity':identity,'baseline_status':cases['DonorCell']['status'],'candidate_status':cases['LimitedLinearMinmod']['status'],'final_dye_kg':{'baseline':a['final_dye_kg'],'candidate':b['final_dye_kg'],'candidate_minus_baseline':{k:b['final_dye_kg'][k]-a['final_dye_kg'][k] for k in a['final_dye_kg']}},'max_velocity_difference_ms':pair['fields']['gate_face_velocity_ms']['max_abs'],'rms_velocity_difference_ms':pair['fields']['gate_face_velocity_ms']['rms'],'boundary_differences_in_original_tolerance_units':pair['boundary_differences_in_original_tolerance_units'],'gross_coast_dye':{k:{'baseline':a[k],'candidate':b[k],'candidate_minus_baseline':b[k]-a[k]} for k in ('gross_coast_dye_out_kg','gross_coast_dye_in_kg')},'iterations':{'baseline_max':a['max_iterations'],'candidate_max':b['max_iterations'],'baseline_retractions':a['boundary_guess_retractions'],'candidate_retractions':b['boundary_guess_retractions']}}
 output['paired_outcomes'].append(row)
for case in r['cases']:
 if case['scheme']=='LimitedLinearMinmod':output['candidate_decisions'].append({'identity':case['identity'],**case['decisions']})
# Compact zero-dye summaries, while complete time differences remain in the full report.
output['zero_dye_diagnostics']=[{'label':v['label'],'boundary_differences_in_original_tolerance_units':v['boundary_differences_in_original_tolerance_units'],'max_velocity_difference_ms':v['fields']['gate_face_velocity_ms']['max_abs'],'actual_accepted_boundary_residuals':v.get('actual_accepted_boundary_residuals'), 'max_iteration_difference':v['intervals'].get('iterations',{}).get('max_abs')} for v in r['zero_dye_diagnostics']]
output['comparison_sha256']=hashlib.sha256((p/'comparison.json').read_bytes()).hexdigest()
with (p/'result-summary.json').open('x') as f:json.dump(output,f,indent=2);f.write('\n')
print(json.dumps({'status':output['status'],'counts':output['counts'],'maximum_candidate_baseline_velocity_difference_ms':max(r['max_velocity_difference_ms'] for r in output['paired_outcomes']),'maximum_zero_dye_velocity_difference_ms':max(r['max_velocity_difference_ms'] for r in output['zero_dye_diagnostics'])}))

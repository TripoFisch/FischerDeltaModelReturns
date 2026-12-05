"""The same matched scoring, with separately declared cycling contrasts."""
import argparse
import importlib.util
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('cycle_shared_scoring',HERE/'score.py')
shared=importlib.util.module_from_spec(spec);spec.loader.exec_module(shared)


def pairs(plan):
    result=[(state['name']+'_legacy',state['name']+'_channel_end','output_only') for state in plan['states']]
    for output in plan['outputs']:
        for mode in ('legacy','channel_end'):
            result.append((f'once_{mode}_10km_'+output,f'cycled_{mode}_10km_'+output,'cycling_vs_once'))
            result.append(('free_'+output,f'cycled_{mode}_10km_'+output,'cycling_vs_free'))
        result.append(('cycled_legacy_10km_'+output,'cycled_channel_end_10km_'+output,'innovation_operator'))
    return result


if __name__=='__main__':
    shared.pairs=pairs
    shared.main()
    parser=argparse.ArgumentParser();parser.add_argument('--out',type=Path,required=True);args=parser.parse_args()
    path=args.out/'results.json';result=json.loads(path.read_text())
    result['postprocessing_sha256'][str(Path(__file__).resolve())]=shared.run.sha(Path(__file__))
    shared.run.save(path,result)

"""Build isolated old/repaired bindings and replay the unchanged river benchmarks."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

root = Path(sys.argv[1]).resolve()
python = '/home/fdmr/venv/bin/python'
env = dict(os.environ, CARGO_HOME='/home/fdmr/.cargo', RUSTUP_HOME='/home/fdmr/.rustup',
           CARGO_TARGET_DIR=str(root / 'binding-target'), CARGO_BUILD_JOBS='1',
           PYO3_PYTHON=python, RAYON_NUM_THREADS='1', OMP_NUM_THREADS='1',
           OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1',
           PATH='/home/fdmr/.cargo/bin:' + os.environ['PATH'])
out = root / 'river-benchmarks-v2'
out.mkdir(exist_ok=False)
receipt = {'base_commit': '2dc34bb2fc28093448d2b067b0e14636956432ee',
           'builds': [], 'runs': [], 'success': False}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def write():
    (out / 'execution.json').write_text(json.dumps(receipt, indent=2) + '\n')

def run(command, log, cwd, environment, timeout=1800):
    start = time.monotonic()
    with log.open('w') as f:
        p = subprocess.run(command, cwd=cwd, env=environment,
                           stdout=f, stderr=subprocess.STDOUT, timeout=timeout)
    return {'command': command, 'returncode': p.returncode, 'elapsed_s': time.monotonic()-start,
            'log': log.name, 'log_sha256': sha(log)}

try:
    for phase in ('baseline2', 'fixed'):
        source = root / phase
        # Cargo fingerprints can reuse a sibling tree's artifact when both
        # trees predate its build. Separate targets bind each wheel to its source.
        buildenv = dict(env, CARGO_TARGET_DIR=str(root / ('binding-target-' + phase)))
        destination = out / phase
        destination.mkdir()
        (destination / 'wheels').mkdir()
        record = {'phase': phase, 'source_sha256': {
            p.relative_to(source).as_posix(): sha(p)
            for p in sorted(source.rglob('*')) if p.is_file()}}
        record['build'] = run([python, '-m', 'pip', 'wheel', '--no-deps',
                               'crates/fdmr-py', '-w', str(destination / 'wheels')],
                              destination / 'build.log', source, buildenv)
        if record['build']['returncode']:
            receipt['builds'].append(record)
            raise RuntimeError('Binding build failed: ' + phase)
        wheels = list((destination / 'wheels').glob('*.whl'))
        if len(wheels) != 1:
            raise RuntimeError('Expected exactly one native binding wheel')
        wheel = wheels[0]
        record['wheel'] = {'path': str(wheel), 'sha256': sha(wheel)}
        record['install'] = run([python, '-m', 'pip', 'install', '--no-deps', '--no-index',
                                 '--target', str(destination / 'python-native'), str(wheel)],
                                destination / 'install.log', source, env)
        if record['install']['returncode']:
            receipt['builds'].append(record)
            raise RuntimeError('Isolated install failed: ' + phase)
        checkenv = dict(env, PYTHONPATH=str(destination / 'python-native'))
        record['import'] = run([python, '-c', 'import fdmr_py; print(fdmr_py.__file__)'],
                               destination / 'import.log', source, checkenv)
        if str(destination / 'python-native') not in (destination / 'import.log').read_text():
            raise RuntimeError('Imported native binding is outside its isolated target')
        modules = list((destination / 'python-native').rglob('*.so'))
        if len(modules) != 1:
            raise RuntimeError('Expected exactly one native module')
        record['native'] = {'path': str(modules[0]), 'sha256': sha(modules[0])}
        expected = '0.2 * (1 - math.exp(-5))' if phase == 'fixed' else '1 - math.exp(-1)'
        code = ('import fdmr_py,math,json; r=fdmr_py.Rng(12705); '
                'p=sum(fdmr_py.dead_zone_switch(False,0.25,100000,r) for _ in range(40000))/40000; '
                'expected=' + expected + '; print(json.dumps(dict(observed=p,expected=expected))); '
                'assert abs(p-expected)<0.008')
        record['native_behavior'] = run([python, '-c', code],
            destination / 'native-behavior.log', source, checkenv)
        if record['native_behavior']['returncode']:
            receipt['builds'].append(record)
            raise RuntimeError('Built native behavior does not match the declared variant')
        receipt['builds'].append(record)
        write()
        print(json.dumps({'built': phase, 'wheel': record['wheel']}), flush=True)

    if receipt['builds'][0]['native']['sha256'] == receipt['builds'][1]['native']['sha256']:
        raise RuntimeError('Old and repaired modules unexpectedly have identical bytes')

    jobs = [(phase, benchmark) for phase in ('baseline2', 'fixed')
            for benchmark in ('rhine_dye', 'maryland_dye')]
    def benchmark(job):
        phase, name = job
        source = root / phase
        destination = out / phase
        native = destination / 'python-native'
        spec = source / 'tools/validation' / name
        inputs = {p.name: sha(p) for p in sorted(spec.iterdir())
                  if p.is_file() and p.name != 'results.json'}
        old_result_sha = sha(spec / 'results.json')
        action = '--check' if phase == 'baseline2' else '--write'
        row = run([python, str(spec / 'simulate.py'), action], destination / (name + '.log'),
                  source, dict(env, PYTHONPATH=str(native)))
        row.update(phase=phase, benchmark=name, inputs_sha256=inputs,
                   original_result_sha256=old_result_sha,
                   result_sha256=sha(spec / 'results.json'))
        if inputs != {p.name: sha(p) for p in sorted(spec.iterdir())
                      if p.is_file() and p.name != 'results.json'}:
            raise RuntimeError('Benchmark input bytes changed')
        (destination / (name + '-results.json')).write_bytes((spec / 'results.json').read_bytes())
        (destination / (name + '-execution.json')).write_text(json.dumps(row, indent=2) + '\n')
        print(json.dumps({'finished': phase + '/' + name, 'returncode': row['returncode'],
                          'elapsed_s': row['elapsed_s']}), flush=True)
        return row
    with ThreadPoolExecutor(max_workers=2) as pool:
        receipt['runs'] = list(pool.map(benchmark, jobs))
    receipt['success'] = all(r['returncode'] == 0 for r in receipt['runs'])
    write()
    if not receipt['success']:
        raise RuntimeError('A river benchmark did not complete successfully')
except BaseException as error:
    receipt['error'] = repr(error)
    write()
    raise

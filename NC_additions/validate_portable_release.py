#!/usr/bin/env python3
"""Recompute added tables/figures in scratch copies, without refitting or modifying this package.

Different Matplotlib versions may produce different figure pixels; use the
recorded rendering environments for the strict pixel checks. See README.txt.
"""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np
import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parent


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def check_table(a, b):
    left = pd.read_csv(a, float_precision='round_trip')
    right = pd.read_csv(b, float_precision='round_trip')
    pd.testing.assert_frame_equal(left, right, check_exact=False, rtol=1e-12, atol=1e-14)
    numeric = left.select_dtypes(include=np.number).columns
    differences = [float(np.nanmax(np.abs(left[c].to_numpy() - right[c].to_numpy())))
                   for c in numeric if left[c].notna().any()]
    return {'rows': len(left), 'columns': len(left.columns),
            'max_absolute_numeric_difference': max(differences, default=0),
            'file_bytes_identical': sha(a) == sha(b), 'passed': True}


def check_npz(a, b):
    with np.load(a, allow_pickle=False) as left, np.load(b, allow_pickle=False) as right:
        assert set(left.files) == set(right.files)
        for key in left.files:
            if left[key].dtype.kind in 'US':
                np.testing.assert_array_equal(left[key], right[key])
            else:
                np.testing.assert_allclose(left[key], right[key], rtol=1e-12, atol=1e-14)
        return {'arrays': sorted(left.files), 'passed': True}


def compare_json_numbers(left, right, ignored=()):
    if isinstance(left, dict):
        assert {k for k in left if k not in ignored} == {k for k in right if k not in ignored}
        for k in left:
            if k not in ignored:
                compare_json_numbers(left[k], right[k], ignored)
    elif isinstance(left, list):
        assert len(left) == len(right)
        for x, y in zip(left, right):
            compare_json_numbers(x, y, ignored)
    elif isinstance(left, (float, int)) and not isinstance(left, bool):
        np.testing.assert_allclose(left, right, rtol=1e-12, atol=1e-14)
    else:
        assert left == right, (left, right)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--benchmark-python', default=sys.executable)
    parser.add_argument('--regional-python', default=sys.executable)
    parser.add_argument('--benchmark-pythonpath')
    parser.add_argument('--regional-pythonpath')
    parser.add_argument('--figure-dir', type=Path, default=ROOT.parents[1] / 'figures')
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    scratch = Path(tempfile.mkdtemp(prefix='glacier-nc-portable-'))
    software = scratch / 'Supplementary_Software'
    cloned = software / 'NC_additions'
    shutil.copytree(ROOT, cloned)
    frozen = ROOT.parent / 'figure_sources/statistics/data/frozen_evaluation.csv.gz'
    target = software / 'figure_sources/statistics/data/frozen_evaluation.csv.gz'
    target.parent.mkdir(parents=True)
    shutil.copy2(frozen, target)
    commands, environments = [], {}
    report = {'started_utc': datetime.now(timezone.utc).isoformat(),
              'scratch_directory': str(scratch), 'package': str(ROOT),
              'model_refitting_performed': False,
              'scope': 'Recompute benchmark rankings, evaluate saved regional predictions, regenerate Fig7/Fig8 in isolated copies.',
              'tables': {}, 'bootstrap_arrays': {}, 'figures': {},
              'frozen_input_sha256': sha(frozen), 'tolerance': {'rtol': 1e-12, 'atol': 1e-14}}
    def run(python, pythonpath, relative, label):
        env = os.environ.copy()
        if pythonpath:
            env['PYTHONPATH'] = pythonpath
        else:
            env.pop('PYTHONPATH', None)
        env['MPLCONFIGDIR'] = str(scratch / ('matplotlib-' + label))
        env['PYTHONDONTWRITEBYTECODE'] = '1'
        cmd = [python, str(cloned / relative)]
        log = scratch / (label + '.log')
        with log.open('w') as stream:
            subprocess.run(cmd, check=True, stdout=stream, stderr=subprocess.STDOUT, env=env)
        commands.append({'command': cmd, 'log': str(log), 'status': 'passed'})
        diagnostic = 'import json,sys,numpy,pandas,matplotlib; print(json.dumps(dict(python=sys.version,numpy=numpy.__version__,pandas=pandas.__version__,matplotlib=matplotlib.__version__)))'
        environments[label] = json.loads(subprocess.check_output([python, '-c', diagnostic], env=env, text=True))
    print('Recomputing fixed benchmark rankings in scratch...', flush=True)
    run(args.benchmark_python, args.benchmark_pythonpath, 'benchmarks/benchmark_rankings.py', 'benchmark')
    print('Evaluating saved regional predictions; no fits...', flush=True)
    run(args.regional_python, args.regional_pythonpath, 'regional_validation/evaluate_regional_validation.py', 'regional_evaluation')
    run(args.regional_python, args.regional_pythonpath, 'regional_validation/plot_regional_validation.py', 'regional_figure')
    bench = ROOT / 'benchmarks/results'
    for source in sorted(bench.iterdir()):
        if source.name.endswith(('.csv', '.csv.gz')):
            relative = source.relative_to(ROOT)
            report['tables'][str(relative)] = check_table(source, cloned / relative)
    reg = ROOT / 'regional_validation'
    for name in ['capture_summary.csv', 'regional_summary.csv', 'paired_capture_differences.csv',
                 'test_event_predictions.csv', 'rankings_fixed.csv.gz']:
        relative = Path('regional_validation') / name
        report['tables'][str(relative)] = check_table(ROOT / relative, cloned / relative)
    for package, location in [('benchmarks', 'results/'), ('regional_validation', '')]:
        relative = Path(package) / (location + 'conditional_cluster_bootstrap.npz')
        report['bootstrap_arrays'][str(relative)] = check_npz(ROOT / relative, cloned / relative)
    compare_json_numbers(json.loads((bench / 'summary.json').read_text()),
                         json.loads((cloned / 'benchmarks/results/summary.json').read_text()))
    compare_json_numbers(json.loads((reg / 'aggregate.json').read_text()),
                         json.loads((cloned / 'regional_validation/aggregate.json').read_text()),
                         ignored=('created_utc', 'inputs_sha256'))
    report['summary_json_content_matches'] = True
    report['aggregate_json_numerical_content_matches'] = True
    report['aggregate_json_ignored_metadata_fields'] = ['created_utc', 'inputs_sha256']
    # Prediction files are immutable and were produced by the original fits.
    manifests = json.loads((reg / 'fold_manifest.json').read_text())
    assert len(manifests) == 39
    for fold in manifests:
        relative = Path('regional_validation/folds') / fold['region'] / 'predictions.csv.gz'
        assert sha(ROOT / relative) == fold['predictions_sha256'] == sha(cloned / relative)
    frozen_record = json.loads((reg / 'prediction_freeze.json').read_text())
    assert frozen_record['sha256'] == sha(reg / 'predictions_fixed.csv.gz')
    assert frozen_record['sha256'] == sha(cloned / 'regional_validation/predictions_fixed.csv.gz')
    report['fixed_predictions'] = {'rows': frozen_record['rows'], 'folds': len(manifests),
                                   'combined_sha256': frozen_record['sha256'],
                                   'all_saved_prediction_hashes_unchanged': True}
    for number, relative in [(7, 'benchmarks/figures/Fig7.png'),
                             (8, 'regional_validation/regional_capture.png')]:
        expected = args.figure_dir / f'Fig{number}.png'
        actual = cloned / relative
        with Image.open(expected) as old_image, Image.open(actual) as new_image:
            old = np.asarray(old_image.convert('RGBA'))
            new = np.asarray(new_image.convert('RGBA'))
            assert old.shape == new.shape, (number, old.shape, new.shape)
            pixels_different = int(np.count_nonzero(np.any(old != new, axis=2)))
            assert pixels_different == 0, (number, pixels_different)
            report['figures'][f'Fig{number}'] = {'dimensions': list(old_image.size),
                                               'pixels_different': pixels_different,
                                               'expected_png_sha256': sha(expected),
                                               'regenerated_png_sha256': sha(actual),
                                               'pdf_and_svg_generated': all(actual.with_suffix(ext).exists() for ext in ['.pdf', '.svg'])}
    for name in ['benchmarks/executed_scripts/benchmark_rankings.py',
                 'regional_validation/executed_scripts/run_regional_validation.py',
                 'regional_validation/executed_scripts/evaluate_regional_validation.py',
                 'regional_validation/executed_scripts/plot_regional_validation.py']:
        assert sha(ROOT / name) == sha(cloned / name)
    report.update(completed_utc=datetime.now(timezone.utc).isoformat(), passed=True,
                  commands=commands, environments=environments,
                  historical_executed_scripts_unchanged=True,
                  validation_script_sha256=sha(__file__))
    destination = args.report or scratch / 'portable_validation_report.json'
    destination.write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'passed': True, 'report': str(destination), 'scratch': str(scratch),
                      'tables': len(report['tables']), 'figures': report['figures']}, indent=2))


if __name__ == '__main__':
    main()

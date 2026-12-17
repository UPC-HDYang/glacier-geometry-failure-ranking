"""Read-only release checks; no model fitting or permutation execution."""
from pathlib import Path
import argparse
import ast
import hashlib
import importlib
import json
import os
import platform
import sys

ROOT = Path(__file__).resolve().parent
DATA = Path(os.environ.get('GLACIER_DATA_ROOT', str(ROOT / 'data'))).expanduser().resolve()
sys.dont_write_bytecode = True


def sha(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--imports', action='store_true')
    ap.add_argument('--data-check', action='store_true')
    ap.add_argument('--hash-data', action='store_true')
    args = ap.parse_args()
    files = sorted(ROOT.rglob('*.py'))
    for p in files:
        ast.parse(p.read_text(), filename=str(p))
    manifest = json.loads((ROOT / 'source_code_manifest.json').read_text())
    for item in manifest:
        assert sha(ROOT / item['file']) == item['portable_sha256'], item['file']
    package_count = 0
    for line in (ROOT / 'SHA256SUMS.txt').read_text().splitlines():
        digest, name = line.split('  ', 1)
        assert sha(ROOT / name) == digest, name
        package_count += 1
    result = {'python': platform.python_version(), 'syntax_checked': len(files),
              'source_records_verified': len(manifest),
              'package_files_verified': package_count, 'fit_or_permutation_runs': 0}
    if args.imports or args.data_check:
        for group in ('WP4', 'WP6', 'WP7'):
            sys.path.insert(0, str(ROOT / group))
        names = ['model_wp6', 'wp6_perm', 'wp6_run', 'model_v2', 'run_v2',
                 'run_v2_supp', 'eval_2026', 'map_events_2026', 'noid_prior_2026',
                 'compute_h1_cold', 'stats_core']
        for name in names:
            importlib.import_module(name)
        result['safe_modules_imported'] = names
    if args.data_check:
        import numpy as np
        import pandas as pd
        import model_v2 as M
        result['numpy'] = np.__version__
        result['pandas'] = pd.__version__
        U = M.load_units()
        labels = pd.read_csv(DATA / 'WP7/catalog_v2/labels_v2.csv', low_memory=False)
        assert np.array_equal(U.rgi_id.values, labels.rgi_id.values)
        counts = {w: {'risk': int(labels[f'y_{w}'].notna().sum()),
                      'events': int(labels[f'y_{w}'].sum())} for w in M.WIN}
        assert len(U) == 132364
        assert [counts[w]['events'] for w in M.WIN] == [19, 7, 14, 28]
        f = pd.read_csv(DATA / 'WP7/prospective/pred_frozen_v2.csv')
        assert len(f) == counts['TE']['risk'] == 132195
        assert f.had_event_2016_2025.sum() == 28
        scores = {}
        ev = f.had_event_2016_2025.astype(bool)
        for a, b in [('B1', 'B0'), ('B2', 'B0'), ('FULL', 'B2')]:
            p, q = f['p10_' + a], f['p10_' + b]
            ps = p.groupby(f.o2region).transform('sum')
            qs = q.groupby(f.o2region).transform('sum')
            scores[f'{a}_vs_{b}'] = float((np.log(p[ev] / ps[ev]) - np.log(q[ev] / qs[ev])).mean())
        assert abs(scores['FULL_vs_B2'] - 0.0763972174) < 1e-8
        result.update(study_units=len(U), counts=counts, frozen_G=scores)
    if args.hash_data:
        data = json.loads((ROOT / 'data_manifest.json').read_text())
        missing = []
        count = 0
        for item in data:
            p = DATA / item['path_under_GLACIER_DATA_ROOT']
            if not p.exists():
                missing.append(item['path_under_GLACIER_DATA_ROOT'])
                continue
            assert sha(p) == item['sha256'], str(p)
            count += 1
        result.update(data_hashes_verified=count, missing_inputs=missing)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()

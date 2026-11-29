"""Diagnostic V1 coefficient/source audit; no model fitting or test predictions."""
import csv
import json
from pathlib import Path

import joblib
import numpy as np

from .external_generalization import clean_phishtank, clean_tranco, load_original_domains
from .features import FEATURE_NAMES, extract_features

ROOT = Path(__file__).resolve().parents[1]
AUDIT_FEATURES = ['slash_count', 'colon_count', 'url_length', 'path_length', 'path_depth',
                  'query_length', 'suspicious_token_count', 'uses_http_not_https',
                  'hostname_length', 'subdomain_depth']


def summarize(x):
    result = {}
    for name in AUDIT_FEATURES:
        values = x[:, FEATURE_NAMES.index(name)].astype(np.float64)
        result[name] = {'count': len(values), 'mean': float(values.mean()), 'std': float(values.std()),
                        'min': float(values.min()), 'p25': float(np.percentile(values, 25)),
                        'p50': float(np.median(values)), 'p75': float(np.percentile(values, 75)),
                        'p95': float(np.percentile(values, 95)), 'max': float(values.max()),
                        'zero_fraction': float(np.mean(values == 0))}
    return result


def main():
    reports = ROOT / 'reports'
    saved = joblib.load(ROOT / 'artifacts' / 'phishsense_url_v1.joblib')
    coefs = saved['model'].named_steps['classifier'].coef_[0]
    order = np.argsort(-np.abs(coefs), kind='stable')
    ranks = {int(index): rank + 1 for rank, index in enumerate(order)}
    coefficients = [{'feature_name': name, 'coefficient': float(coefs[i]), 'absolute_rank': ranks[i]}
                    for i, name in enumerate(FEATURE_NAMES)]
    positive = sorted((r for r in coefficients if r['coefficient'] > 0), key=lambda r: -r['coefficient'])[:15]
    negative = sorted((r for r in coefficients if r['coefficient'] < 0), key=lambda r: r['coefficient'])[:15]
    print('V1 coefficient census: positive top', len(positive), 'negative available', len(negative), flush=True)
    xs, ys = [], []
    for split in ('train', 'validation'):
        with (ROOT / 'data' / 'processed' / f'{split}.csv').open(encoding='utf-8', newline='') as source:
            for row in csv.DictReader(source):
                xs.append(extract_features(row['url']))
                ys.append(int(row['label']))
    x, y = np.asarray(xs, dtype=np.float32), np.asarray(ys)
    summaries = {'PhiUSIIL_benign': summarize(x[y == 0]), 'PhiUSIIL_phishing': summarize(x[y == 1])}
    original, _ = load_original_domains()
    phish, _ = clean_phishtank(original)
    tranco, _ = clean_tranco(original, {r['domain'] for r in phish})
    for name, rows in [('PhishTank_phishing', phish), ('Tranco_proxy', tranco)]:
        print('V1 feature distribution audit', name, len(rows), flush=True)
        summaries[name] = summarize(np.asarray([extract_features(r['url']) for r in rows], dtype=np.float32))
    shifts = []
    for left, right in [('PhiUSIIL_benign', 'Tranco_proxy'), ('PhiUSIIL_phishing', 'PhishTank_phishing')]:
        for name in AUDIT_FEATURES:
            a, b = summaries[left][name], summaries[right][name]
            pooled_sd = np.sqrt((a['std']**2 + b['std']**2)/2)
            smd = abs(a['mean'] - b['mean']) / pooled_sd if pooled_sd else None
            constant_shift = a['std'] == 0 and abs(a['mean'] - b['mean']) > 1e-12
            shifts.append({'comparison': f'{left} vs {right}', 'feature': name,
                           'absolute_standardized_mean_difference': float(smd) if smd is not None else None,
                           'development_constant_shift': bool(constant_shift),
                           'severe_shift': bool(constant_shift or (smd is not None and smd >= 1.))})
    audit = {'coefficient_units': 'standardized inputs from train-fitted StandardScaler; not raw per-unit coefficients',
             'positive_top_15': positive, 'negative_top_15_or_all_available': negative,
             'negative_feature_count': int(np.sum(coefs < 0)), 'all_coefficients': coefficients,
             'PhiUSIIL_scope': 'TRAIN+VALIDATION only; original test not used for feature-distribution decisions',
             'source_feature_distributions': summaries, 'distribution_shift_flags': shifts,
             'interpretation': 'Descriptive associations and source shifts do not isolate causation. V2 repair choices address representation equivalence, not individual external examples.'}
    (reports / 'v1_feature_bias_audit.json').write_text(json.dumps(audit, indent=2) + '\n', encoding='utf-8')
    lines = ['# V1 feature bias audit', '', '## Frozen model coefficient census', '',
             audit['coefficient_units'], '', 'Positive coefficients:', '',
             '| Feature | Coefficient | Absolute rank |', '| --- | --- | --- |']
    lines += [f"| {r['feature_name']} | {r['coefficient']} | {r['absolute_rank']} |" for r in positive]
    lines += ['', f"Negative coefficients: only {audit['negative_feature_count']} exist; no positive coefficients are relabeled to fill 15 slots.", '',
              '| Feature | Coefficient | Absolute rank |', '| --- | --- | --- |']
    lines += [f"| {r['feature_name']} | {r['coefficient']} | {r['absolute_rank']} |" for r in negative]
    lines += ['', '## Source feature distributions', '', audit['PhiUSIIL_scope'],
              'External rows are the original cleaned, domain-excluded snapshots used for V1. Tranco is a popular-domain proxy, not verified benign.', '',
              '```json', json.dumps(summaries, indent=2), '```', '', '## Severe-shift flags', '',
              'Flagging rule fixed for this descriptive audit: absolute pooled standardized mean difference >=1, or a change from a constant development feature. This is not a statistical/causal guarantee.', '',
              '```json', json.dumps(shifts, indent=2), '```', '',
              '## Interpretation', '',
              'Whole-URL slash_count has the largest absolute standardized coefficient (15.97). All development benign URLs have an empty path and two scheme slashes, while prescribed Tranco roots have a slash path and three whole-URL slashes.',
              'HTTP usage also has a large coefficient and class/source imbalance; hostname ratios, token lengths and digit features carry additional source associations.',
              'colon_count includes the scheme colon, which is constant syntax; explicit port and IP indicators already represent much of its meaningful authority signal. V2 removes this dedicated feature.',
              'The audit does not prove a single-feature cause. Canonical root/default-port equivalence and component syntax definitions are repaired in V2; remaining collection/class artifacts must be tested honestly.',
              'No V1 artifact, original test score, model weight or threshold is changed.', '']
    (reports / 'V1_FEATURE_BIAS_AUDIT.md').write_text('\n'.join(lines), encoding='utf-8')
    print('V1 feature bias audit saved; severe flags', [r for r in shifts if r['severe_shift']], flush=True)


if __name__ == '__main__':
    main()

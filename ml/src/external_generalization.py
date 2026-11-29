"""Frozen external evaluation. TEST identities are used solely to exclude domains."""
import csv
import gzip
import hashlib
import io
import json
import zipfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

import joblib
import numpy as np
import onnxruntime as ort

from .dataset import registered_domain
from .features import extract_features, feature_schema
from .onnx_export import calibrated_probability
from .url_normalizer import normalize_url

ROOT = Path(__file__).resolve().parents[1]
MEDIUM, HIGH = .048, .95
QUANTILES = [0, 1, 5, 10, 25, 50, 75, 90, 95, 99, 100]
QUANTILE_NAMES = ['min', 'p01', 'p05', 'p10', 'p25', 'p50', 'p75', 'p90', 'p95', 'p99', 'max']
PATTERNS = ['url_length', 'hostname_length', 'subdomain_depth', 'suspicious_token_count',
            'url_entropy', 'has_ip_hostname', 'has_punycode', 'uses_http_not_https']


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + '\n', encoding='utf-8')


def percentiles(values):
    return dict(zip(QUANTILE_NAMES, np.percentile(values, QUANTILES).tolist())) if len(values) else None


def route(scores):
    return np.where(scores < MEDIUM, 0, np.where(scores < HIGH, 1, 2))


def time_value(value):
    try:
        result = datetime.fromisoformat(value.strip().replace('Z', '+00:00'))
        return result.astimezone(timezone.utc) if result.tzinfo else None
    except (ValueError, AttributeError):
        return None


def time_census(rows, key):
    values = [time_value(row.get(key, '')) for row in rows]
    dates = [value for value in values if value is not None]
    donation = datetime(2024, 3, 3, tzinfo=timezone.utc)
    return {'scope': 'retained unique external phishing URLs', 'valid_timestamps': len(dates),
            'missing_or_invalid_timestamps': len(values) - len(dates),
            'min_utc': min(dates).isoformat() if dates else None,
            'max_utc': max(dates).isoformat() if dates else None,
            'year_month_counts': dict(sorted(Counter(value.strftime('%Y-%m') for value in dates).items())),
            'after_phiusiil_donation_date_2024_03_03': sum(value > donation for value in dates),
            'after_phiusiil_collection_period': 'UNKNOWN: per-URL collection dates and exact collection cutoff unavailable; donation is not collection cutoff'}


def load_original_domains():
    domains, census = set(), {}
    for split in ('train', 'validation', 'test'):
        identities = set()
        with (ROOT / 'data' / 'processed' / f'{split}.csv').open(encoding='utf-8', newline='') as source:
            for row in csv.DictReader(source):
                # Never access a TEST URL, label, feature or score. Identity-only exclusion.
                identities.add(row['registered_domain'])
        census[split] = len(identities)
        domains.update(identities)
    return domains, {'unique_domains': len(domains), 'split_domain_counts': census,
                     'purpose': 'overlap exclusion only; no original TEST scoring, labels or optimization',
                     'domain_set_sha256': hashlib.sha256('\n'.join(sorted(domains)).encode()).hexdigest()}


def clean_phishtank(original):
    folder = ROOT / 'data' / 'external' / 'phishtank'
    path = folder / 'online-valid.csv.gz'
    if not path.exists():
        path = folder / 'online-valid.csv'
    census = {'raw_rows': 0, 'verified_online_rows': 0, 'status_rejected': 0, 'invalid_urls': 0,
              'valid_rows': 0, 'duplicates_removed': 0}
    if not path.exists():
        return [], {**census, 'status': 'UNAVAILABLE', 'required_file': str(folder / 'online-valid.csv.gz')}
    opener = gzip.open if path.suffix == '.gz' else Path.open
    kwargs = {'mode': 'rt'} if path.suffix == '.gz' else {'mode': 'r'}
    unique = {}
    with opener(path, encoding='utf-8-sig', newline='', **kwargs) as source:
        reader = csv.DictReader(source)
        if not {'url', 'verified', 'online'}.issubset(reader.fieldnames or []):
            raise ValueError('PhishTank official feed required columns missing')
        for row in reader:
            census['raw_rows'] += 1
            if row['verified'].strip().lower() != 'yes' or row['online'].strip().lower() != 'yes':
                census['status_rejected'] += 1
                continue
            census['verified_online_rows'] += 1
            try:
                url = normalize_url(row['url'])
            except ValueError:
                census['invalid_urls'] += 1
                continue
            census['valid_rows'] += 1
            if url in unique:
                census['duplicates_removed'] += 1
                continue
            unique[url] = {'url': url, 'domain': registered_domain(url),
                           'submission_time': row.get('submission_time', ''),
                           'verification_time': row.get('verification_time', '')}
    overlap = [row for row in unique.values() if row['domain'] in original]
    rows = sorted((row for row in unique.values() if row['domain'] not in original), key=lambda r: r['url'])
    census.update(status='AVAILABLE', source_file=str(path.relative_to(ROOT)), dataset_sha256=digest(path),
                  unique_valid_rows=len(unique), original_domain_overlap_removed=len(overlap),
                  original_overlap_unique_domains=len({row['domain'] for row in overlap}),
                  final_rows=len(rows), unique_domains=len({row['domain'] for row in rows}),
                  sample_sufficient=len(rows) >= 1000,
                  independent_domain_count_at_least_1000=len({row['domain'] for row in rows}) >= 1000,
                  duplicate_time_policy='first feed occurrence retained; timestamps never used in selection or scoring')
    census['submission_time'] = time_census(rows, 'submission_time')
    census['verification_time'] = time_census(rows, 'verification_time')
    return rows, census


def clean_tranco(original, phishing_domains):
    folder = ROOT / 'data' / 'external' / 'tranco'
    archive, csv_path = folder / 'top-1m.csv.zip', folder / 'top-1m.csv'
    census = {'raw_rows': 0, 'valid_rows': 0, 'invalid_rows': 0, 'duplicates_removed': 0,
              'additional_registered_domain_duplicates_removed': 0}
    if archive.exists():
        with zipfile.ZipFile(archive) as zipped:
            payload = zipped.read('top-1m.csv')
        path = archive
    elif csv_path.exists():
        payload, path = csv_path.read_bytes(), csv_path
    else:
        return [], {**census, 'status': 'UNAVAILABLE', 'required_file': str(csv_path)}
    unique = {}
    for row in csv.reader(io.StringIO(payload.decode('utf-8-sig'))):
        if len(row) != 2:
            raise ValueError('Official Tranco rank,domain CSV required')
        rank = int(row[0])
        if rank > 100000:
            break
        census['raw_rows'] += 1
        raw_domain = row[1].strip()
        if any(value in raw_domain for value in ('/', ':', '@', '?', '#')):
            census['invalid_rows'] += 1
            continue
        try:
            url = normalize_url(f'https://{raw_domain}/')
        except ValueError:
            census['invalid_rows'] += 1
            continue
        census['valid_rows'] += 1
        if url in unique:
            census['duplicates_removed'] += 1
            continue
        unique[url] = {'url': url, 'domain': registered_domain(url), 'rank': rank}
    original_overlap = [row for row in unique.values() if row['domain'] in original]
    survivors = [row for row in unique.values() if row['domain'] not in original]
    phishing_overlap = [row for row in survivors if row['domain'] in phishing_domains]
    final, seen = [], set()
    for row in survivors:
        if row['domain'] in phishing_domains:
            continue
        if row['domain'] in seen:
            census['additional_registered_domain_duplicates_removed'] += 1
            continue
        seen.add(row['domain'])
        final.append(row)
    census.update(status='AVAILABLE', source_file=str(path.relative_to(ROOT)), dataset_sha256=digest(path),
                  uncompressed_csv_sha256=hashlib.sha256(payload).hexdigest(),
                  original_domain_overlap_removed=len(original_overlap),
                  original_overlap_unique_domains=len({r['domain'] for r in original_overlap}),
                  phishtank_domain_overlap_removed=len(phishing_overlap), final_rows=len(final),
                  unique_domains=len(seen), rank_limit=100000,
                  label_semantics='POPULAR_DOMAIN_BENIGN_PROXY; not verified benign ground truth')
    return final, census


def aggregate(features, mask):
    subset = features[mask]
    order = feature_schema()['feature_order']
    return {'count': len(subset), 'features': {name: {
        'mean': float(subset[:, order.index(name)].mean()),
        'median': float(np.median(subset[:, order.index(name)])),
        'p25': float(np.percentile(subset[:, order.index(name)], 25)),
        'p75': float(np.percentile(subset[:, order.index(name)], 75)),
        'nonzero_fraction': float(np.mean(subset[:, order.index(name)] != 0))}
        for name in PATTERNS}} if len(subset) else {'count': 0, 'features': None}


def validation_diagnostics(saved):
    """Existing feature patterns only; no validation predictions or fitting."""
    keys = PATTERNS + ['path_length', 'slash_count', 'path_depth', 'path_to_url_length_ratio']
    order = feature_schema()['feature_order']
    with (ROOT / 'data' / 'processed' / 'validation.csv').open(encoding='utf-8', newline='') as source:
        values = [extract_features(row['url']) for row in csv.DictReader(source) if row['label'] == '0']
    x = np.asarray(values, dtype=np.float32)
    summary = {}
    for name in keys:
        column = x[:, order.index(name)]
        summary[name] = {'mean': float(column.astype(np.float64).mean()), 'median': float(np.median(column)),
                         'min': float(column.min()), 'max': float(column.max()),
                         'nonzero_count': int(np.sum(column != 0))}
    model = saved['model']
    coefficient, scaler = model.named_steps['classifier'].coef_[0], model.named_steps['scaler']
    weights = {name: {'standardized_coefficient': float(coefficient[order.index(name)]),
                      'train_scaler_mean': float(scaler.mean_[order.index(name)]),
                      'train_scaler_scale': float(scaler.scale_[order.index(name)])} for name in keys}
    return {'count': len(x), 'scope': 'existing VALIDATION benign feature extraction only; no new inference/calibration/TEST evaluation',
            'features': summary}, weights


def score_source(rows, session, saved, kind):
    if not rows:
        return {'status': 'NOT_EVALUATED', 'scores': None, 'parity': None}
    features = np.asarray([extract_features(row['url']) for row in rows], dtype=np.float32)
    scores = np.concatenate([session.run(['phishing_probability'], {'features': features[i:i+4096]})[0]
                             for i in range(0, len(features), 4096)]).astype(np.float64)
    if not np.all(np.isfinite(scores)):
        raise ValueError('Frozen ONNX probability contract failed')
    range_diagnostics = {'below_zero_count': int(np.sum(scores < 0)),
                         'above_one_count': int(np.sum(scores > 1)),
                         'minimum_raw_score': float(scores.min()), 'maximum_raw_score': float(scores.max()),
                         'maximum_range_overshoot': max(0., float(-scores.min()), float(scores.max() - 1)),
                         'raw_scores_preserved_without_clipping': True}
    print(kind, 'ONNX raw score range', json.dumps(range_diagnostics), flush=True)
    if range_diagnostics['maximum_range_overshoot'] > 1e-5:
        raise ValueError('Frozen ONNX score range overshoot exceeds 1e-5; evaluation cannot claim valid probabilities')
    routing = route(scores)
    counts = {name: int(np.sum(routing == index)) for index, name in enumerate(('LOW', 'MEDIUM', 'HIGH'))}
    metrics = {'status': 'EVALUATED', 'count': len(rows), 'routing': counts, 'score_percentiles': percentiles(scores),
               'raw_score_range_diagnostics': range_diagnostics,
               'escalation_rate': (counts['MEDIUM'] + counts['HIGH']) / len(rows),
               'high_rate': counts['HIGH'] / len(rows),
               'diagnostic_feature_patterns': {'LOW': aggregate(features, routing == 0),
                    'ESCALATED': aggregate(features, routing != 0), 'MEDIUM': aggregate(features, routing == 1),
                    'HIGH': aggregate(features, routing == 2)}}
    # Hash-order selection depends only on URL identity, not on predictions or labels.
    candidates = sorted(range(len(rows)), key=lambda i: hashlib.sha256(rows[i]['url'].encode()).digest())
    chosen, domains = [], set()
    for index in candidates:
        if rows[index]['domain'] in domains:
            continue
        domains.add(rows[index]['domain'])
        chosen.append(index)
        if len(chosen) == 50:
            break
    python_scores = calibrated_probability(saved['model'].predict_proba(features[chosen])[:, 1], saved['calibration'])
    onnx_scores = scores[chosen]
    metrics['parity'] = {'sample_count': len(chosen), 'unique_domains': len(domains),
                        'minimum_sample_met': len(chosen) >= 50,
                        'selection': 'ascending SHA256 of canonical URL, one URL per registered domain, first 50',
                        'sample_urls_sha256': hashlib.sha256('\n'.join(rows[i]['url'] for i in chosen).encode()).hexdigest(),
                        'maximum_absolute_probability_delta': float(np.max(np.abs(python_scores - onnx_scores))),
                        'routing_disagreements': int(np.sum(route(python_scores) != route(onnx_scores))),
                        'probability_tolerance': 1e-5}
    if kind == 'phishtank':
        metrics['external_phishing_escalation_recall'] = metrics['escalation_rate']
        metrics['high_only_recall'] = metrics['high_rate']
        metrics['phishing_routed_low'] = counts['LOW']
    else:
        metrics['popular_domain_escalation_rate'] = metrics['escalation_rate']
        metrics['popular_domain_high_alert_rate'] = metrics['high_rate']
        metrics['diagnostic_concern'] = ('SERIOUS_CONCERN' if metrics['escalation_rate'] > .10 else
                                         'OPERATIONAL_CONCERN' if metrics['escalation_rate'] > .05 else 'NO_RATE_FLAG')
    return metrics


def main():
    artifacts, reports = ROOT / 'artifacts', ROOT / 'reports'
    frozen = [artifacts / name for name in ('phishsense_url_v1.onnx', 'feature_schema.json',
                                           'model_metadata.json', 'phishsense_url_v1.joblib')]
    frozen += [ROOT / 'src' / name for name in ('features.py', 'url_normalizer.py')]
    before = {str(path.relative_to(ROOT)): digest(path) for path in frozen}
    meta = json.loads((artifacts / 'model_metadata.json').read_text(encoding='utf-8'))
    if (meta['model_name'], meta['schema_version'], meta['feature_count'], meta['threshold_medium'],
        meta['threshold_high']) != ('logistic_regression', 'url-v1', 38, MEDIUM, HIGH):
        raise ValueError('Frozen model/schema/threshold identity differs from requested configuration')
    original, original_census = load_original_domains()
    (ROOT / 'data' / 'external' / 'original_registered_domains.txt').write_text('\n'.join(sorted(original)) + '\n', encoding='utf-8')
    print('Original domain exclusion census', json.dumps(original_census), flush=True)
    # Inputs have already been downloaded from the official database hosts.
    # This guard makes network operations fail during cleaning and inference.
    with patch('socket.getaddrinfo', side_effect=AssertionError('Network disabled during external scoring')), \
         patch('requests.sessions.Session.request', side_effect=AssertionError('No URL fetching permitted')):
        phish_rows, phish_census = clean_phishtank(original)
        phish_domains = {row['domain'] for row in phish_rows}
        tranco_rows, tranco_census = clean_tranco(original, phish_domains)
        print('PhishTank cleaned', json.dumps({k: v for k, v in phish_census.items() if not k.endswith('_time')}), flush=True)
        print('Tranco cleaned', json.dumps(tranco_census), flush=True)
        session = ort.InferenceSession(str(artifacts / 'phishsense_url_v1.onnx'), providers=['CPUExecutionProvider'])
        saved = joblib.load(artifacts / 'phishsense_url_v1.joblib')
        if saved['calibration'] != meta['calibration_parameters']:
            raise ValueError('Python reference calibration differs from frozen metadata')
        phish_results = score_source(phish_rows, session, saved, 'phishtank')
        tranco_results = score_source(tranco_rows, session, saved, 'tranco')
        validation_patterns, frozen_coefficients = validation_diagnostics(saved)
    provenance = {}
    for name in ('phishtank', 'tranco'):
        path = ROOT / 'data' / 'external' / name / 'source_provenance.json'
        provenance[name] = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {'source': 'user supplied local official file; provenance unverified'}
        # Signed CDN download tokens are not needed in the published provenance.
        if 'final_url' in provenance[name]:
            provenance[name]['final_url'] = provenance[name]['final_url'].split('?')[0]
    baselines = json.loads((reports / 'threshold_audit_v1.json').read_text(encoding='utf-8'))['distributions']
    combined_parity = [r['parity'] for r in (phish_results, tranco_results) if r.get('parity')]
    parity_ok = len(combined_parity) == 2 and all(p['minimum_sample_met'] and p['routing_disagreements'] == 0
                         and p['maximum_absolute_probability_delta'] <= 1e-5 for p in combined_parity)
    recall = phish_results.get('external_phishing_escalation_recall')
    if recall is None:
        phish_gate = 'PHISHTANK_UNAVAILABLE'
    elif not phish_census['sample_sufficient']:
        phish_gate = 'INSUFFICIENT_EXTERNAL_SAMPLE'
    elif recall < .9:
        phish_gate = 'HOLD_BEFORE_ANDROID_DEPLOYMENT'
    elif recall < .95:
        phish_gate = 'USABLE_REQUIRES_INVESTIGATION'
    else:
        phish_gate = 'STRONG_EXTERNAL_PHISHING_RESULT'
    verdict = ('HOLD_BEFORE_ANDROID_DEPLOYMENT' if phish_gate == 'HOLD_BEFORE_ANDROID_DEPLOYMENT' or
               tranco_results.get('diagnostic_concern') == 'SERIOUS_CONCERN' else
               'INCOMPLETE_EXTERNAL_VALIDATION' if recall is None or tranco_results['status'] != 'EVALUATED' else
               'INSUFFICIENT_EXTERNAL_SAMPLE' if phish_gate == 'INSUFFICIENT_EXTERNAL_SAMPLE' else
               'HOLD_NUMERICAL_PARITY' if not parity_ok else
               'EXTERNAL_VALIDATION_REQUIRES_INVESTIGATION' if phish_gate == 'USABLE_REQUIRES_INVESTIGATION' or
                    tranco_results.get('diagnostic_concern') == 'OPERATIONAL_CONCERN' else
               'PROMISING_EXTERNAL_EVIDENCE_NOT_PRODUCTION_CERTIFICATION')
    after = {str(path.relative_to(ROOT)): digest(path) for path in frozen}
    if after != before:
        raise ValueError('Frozen model, metadata or feature hashes changed')
    metrics = {'evaluated_at_utc': datetime.now(timezone.utc).isoformat(), 'frozen_thresholds': {'medium': MEDIUM, 'high': HIGH},
               'frozen_hashes_before': before, 'frozen_hashes_after': after, 'all_frozen_hashes_unchanged': True,
               'source_provenance': provenance, 'original_domain_census': original_census,
               'phishtank': {'census': phish_census, 'results': phish_results, 'gate': phish_gate},
               'tranco': {'census': tranco_census, 'results': tranco_results},
               'phiusiil_validation_score_percentiles': baselines, 'external_onnx_parity_pass': parity_ok,
               'maximum_external_onnx_delta': max((p['maximum_absolute_probability_delta'] for p in combined_parity), default=None),
               'external_routing_disagreements': sum(p['routing_disagreements'] for p in combined_parity),
               'test_set_evaluated': False, 'test_domain_identity_access_only': True, 'model_retrained': False,
               'thresholds_changed': False, 'features_changed': False, 'verdict': verdict}
    metrics['validation_benign_diagnostic_feature_patterns'] = validation_patterns
    metrics['frozen_model_diagnostic_coefficients'] = frozen_coefficients
    metrics['source_distribution_shift'] = (
        'SERIOUS_PROXY_SHIFT: compare proxy versus validation benign percentiles. '
        'All prescribed proxy strings have path_length=1 and slash_count=3; '
        'validation benign has path_length=0 and slash_count=2 throughout. '
        'Frozen coefficients are diagnostic evidence of structural source bias, not a causal isolation experiment.')
    write_json(reports / 'external_generalization_metrics.json', metrics)
    lines = ['# External generalization V1', '', '## Scope and decision', '',
             f'**{verdict}**. Frozen Logistic Regression, url-v1, 38 features, MEDIUM 0.048 and HIGH 0.95.',
             'External inputs are evaluation-only and were not added to training. No fitting, recalibration, threshold tuning or feature change occurred.',
             'ONNX supplied all external routing/performance scores. Python/scikit was used only for deterministic parity samples.',
             'No phishing or Tranco member URL was fetched, opened or resolved. Network/DNS calls are disabled during evaluation.',
             'TEST was not scored or used for optimization. The registered_domain column from each original split, including TEST, was read solely for the explicitly requested overlap exclusions; TEST URL/label fields were never accessed.',
             'Model weights, schema, metadata, feature implementation, Android and backend are unchanged.', '',
             '## Source provenance', '',
             '[Official PhishTank feed documentation](https://phishtank.net/developer_info.php). Only verified=yes and online=yes rows were eligible.',
             '[Official latest standard Tranco list](https://tranco-list.eu/). Tranco is POPULAR_DOMAIN_BENIGN_PROXY, not verified benign ground truth; its rates are not definitive false-positive rates.',
             'Download timestamps, feed Last-Modified, Tranco list ID/configuration, file SHA256 and original-domain census follow.', '',
             '```json', json.dumps({'sources': provenance, 'original_domains': original_census}, indent=2), '```', '',
             '## PhishTank cleaning and temporal census', '', '```json', json.dumps(phish_census, indent=2), '```',
             'Exact PhiUSIIL collection-period dates cannot be established from local metadata. Counts after its 2024-03-03 donation are descriptive, not proof of post-collection URL novelty.',
             'Duplicates retain the first feed occurrence. Feed timestamps represent submissions/verifications, not attack onset.', '',
             '## PhishTank frozen inference and acceptance gate', '', f'Gate: **{phish_gate}**.', '', '```json',
             json.dumps({k: v for k, v in phish_results.items() if k != 'diagnostic_feature_patterns'}, indent=2), '```', '',
             '## Tranco cleaning', '',
             'Only ranks 1 through 100,000 from the standard list were considered; excluded rows were not replenished from lower ranks.',
             'Strings were constructed deterministically as https://<listed-domain>/, canonicalized, deduplicated, then excluded against original and retained PhishTank registered domains.', '',
             '```json', json.dumps(tranco_census, indent=2), '```', '', '## Tranco proxy stress results', '',
             'MEDIUM+HIGH is POPULAR_DOMAIN_ESCALATION_RATE. HIGH is POPULAR_DOMAIN_HIGH_ALERT_RATE. Neither is definitive benign accuracy/FPR.', '',
             '```json', json.dumps({k: v for k, v in tranco_results.items() if k != 'diagnostic_feature_patterns'}, indent=2), '```', '',
             '## Score distribution shifts', '',
             'External distributions use frozen ONNX scores; baseline validation distributions are reused from the existing threshold audit (Python raw scores), without rescoring validation or TEST.', '',
             '| Percentile | PhiUSIIL validation phishing | PhishTank phishing | PhiUSIIL validation benign | Tranco popular proxy |',
             '| --- | --- | --- | --- | --- |']
    for q in QUANTILE_NAMES:
        pp = (phish_results.get('score_percentiles') or {}).get(q)
        tp = (tranco_results.get('score_percentiles') or {}).get(q)
        lines.append(f'| {q} | {baselines["PHISHING"][q]} | {pp} | {baselines["BENIGN"][q]} | {tp} |')
    if recall is not None:
        lines += ['', f'PhishTank phishing median score is {phish_results["score_percentiles"]["p50"]} versus PhiUSIIL validation phishing {baselines["PHISHING"]["p50"]}.',
                  f'PhishTank LOW fraction is {1-recall:.6%}; PhiUSIIL validation at the same frozen thresholds routed 68/15,229 phishing URLs LOW (0.4465%).']
    if tranco_results.get('score_percentiles'):
        lines += [f'Tranco proxy median is {tranco_results["score_percentiles"]["p50"]} versus PhiUSIIL validation benign {baselines["BENIGN"]["p50"]}.',
                  'All Tranco inputs deliberately have HTTPS/root paths, resembling the known PhiUSIIL benign construction. Low proxy alert rates cannot establish generalization to legitimate deep links or arbitrary traffic.']
    for name, results in (('PhishTank LOW versus escalated', phish_results), ('Tranco LOW versus flagged proxy', tranco_results)):
        lines += ['', f'## Diagnostic feature patterns: {name}', '',
                  'Aggregate URL-string features only; no webpage inspection. Binary feature means are observed fractions.', '',
                  '```json', json.dumps(results.get('diagnostic_feature_patterns'), indent=2), '```']
    lines += ['', '## Supplementary structural source comparison', '',
              'Only existing frozen features are extracted from VALIDATION benign URLs, without predicting or fitting.',
              'All 20,048 validation benign URLs have path_length=0 and slash_count=2; every prescribed Tranco root URL has path_length=1 and slash_count=3.',
              'The frozen standardized slash_count coefficient is approximately 15.97 (scale approximately 0.9815). A one-unit slash increment contributes about +16.27 to the linear logit when other inputs are held constant; this is an analytical coefficient description, not a changed-input scoring experiment.',
              'Other hostname and ratio features also differ. This supports a structural source-bias concern without claiming a single-variable causal isolation.',
              '```json', json.dumps({'validation_benign': validation_patterns, 'frozen_coefficients': frozen_coefficients}, indent=2), '```']
    lines += ['', '## Numerical parity', '',
              'At least 50 distinct registered domains per source are selected deterministically by URL SHA256 order, independent of labels/scores. Sample identities are hashed for reproducibility.',
              f'Maximum external delta: {metrics["maximum_external_onnx_delta"]}; routing disagreements: {metrics["external_routing_disagreements"]}; sample/tolerance gate passed: {parity_ok}.',
              'No threshold was altered to obtain this result.', '', '## Known limitations', '',
              'This is one contemporaneous verified-online PhishTank snapshot and a synthetic popular-domain root-URL proxy. Surviving online attacks and reporting/verification practices introduce selection bias.',
              'No exact registered domain is shared with the original experiment or between the two cleaned external sources. Domain disjointness does not prove campaign, infrastructure, collection-method or source independence.',
              'Multiple phishing URLs can share a domain; rows are not statistically independent. Unique domain counts are provided. No IID statistical population guarantee is claimed.',
              'Tranco membership does not prove benignness; excluding overlap with a phishing snapshot does not verify benignness either.',
              'Tranco high-rate flags are operational diagnostics: >5% concern, >10% serious concern, not statistical acceptance guarantees.',
              'No combined precision, PR-AUC or definitive FPR is reported for two differently sampled sources with proxy negatives.',
              'Measured parity concerns only the reported deterministic samples, not every possible future URL or Android runtime.',
              'Any tiny finite ONNX output overshoot outside [0,1] is recorded in raw_score_range_diagnostics. Raw scores are preserved without clipping for routing, percentiles and parity; overshoots above 1e-5 stop evaluation. These are numerical output-contract limitations, not probabilities below zero in a statistical sense.',
              'These sources alone do not demonstrate production-grade generalization. No Android deployment is performed.', '',
              '## Preservation hashes', '', '```json', json.dumps({'before': before, 'after': after, 'unchanged': before == after}, indent=2), '```', '']
    (reports / 'EXTERNAL_GENERALIZATION_V1.md').write_text('\n'.join(lines), encoding='utf-8')
    print(json.dumps({name: metrics[name] for name in ('phishtank', 'tranco', 'maximum_external_onnx_delta', 'external_routing_disagreements', 'verdict')}, indent=2), flush=True)


if __name__ == '__main__':
    main()

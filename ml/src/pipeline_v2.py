"""Independent V2 experiment. Never writes a V1 artifact or trains on external data."""
import csv
import hashlib
import json
import math
import platform
import time
import unittest
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import onnx
import onnxruntime as ort
from onnx import TensorProto, helper, numpy_helper
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from skl2onnx import convert_sklearn
from skl2onnx.common.data_types import FloatTensorType

from .dataset import SEED, Record, grouped_partition, overlap_checks, registered_domain, write_processed
from .evaluation import metrics, threshold_tradeoffs
from .external_generalization import clean_phishtank, clean_tranco, load_original_domains, percentiles
from .features_v2 import FEATURE_COUNT, FEATURE_NAMES, extract_features, feature_schema
from .onnx_export import PARITY_URLS, calibrated_probability
from .url_normalizer_v2 import normalize_url

ROOT = Path(__file__).resolve().parents[1]
POLICY = {
    'C_grid': [.01, .03, .1, .3, 1.], 'seed': 42,
    'selection': 'Within .002 of best decision PR-AUC, .005 of best Brier/FPR, and .005 of best recall; minimize saturation fraction then C. If no joint qualifier, best PR-AUC then smallest C.',
    'saturation_definition': 'p<=1e-6 or p>=1-1e-6',
    'calibration': 'Sigmoid fit on separate validation calibration subset; adopt positive slope only if decision Brier improves >=.0001 and >=1% relative, without increasing saturation >.01 absolute.',
    'medium': '99.5% empirical recall frontier, rounded down to .001 with validation numerical clearance. Report 99/99.5/99.9 tradeoffs. Workload is disclosed, not tuned to external results.',
    'high': 'Empirical precision >=99.5%, conservative score at least .95, rounded up .001, gap>=.001; fall back to attainable 99% only if 99.5% unavailable.',
    'threshold_gap_minimum': .001, 'validation_boundary_clearance': 1e-5,
    'development_external_gate': 'PhishTank escalation recall>=.95; Tranco escalation<=.05 for clean diagnostic pass (> .05 HOLD operational concern, > .10 serious concern); no near-universal alerts; invariance disagreements zero.',
    'test_role': 'INTERNAL_REFERENCE_TEST, observed V1 domains; not pristine external benchmark',
    'external_role': 'DEVELOPMENT_EXTERNAL_STRESS_SETS; previously observed in V1; never train/fit/calibrate/select C/thresholds using them',
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + '\n', encoding='utf-8')


def arrays(rows):
    return np.asarray([extract_features(r.url) for r in rows], dtype=np.float32), np.asarray([r.label for r in rows], dtype=np.int64)


def load_v2_dataset(path):
    census = {'raw_rows': 0, 'invalid_rows': 0, 'valid_rows': 0, 'duplicates_removed': 0,
              'conflicting_urls_removed': 0, 'conflicting_rows_removed': 0,
              'source_label_counts': {'0': 0, '1': 0}, 'label_mapping': {'0': 1, '1': 0},
              'used_columns': ['URL', 'label'], 'dataset_sha256': sha(path)}
    groups = defaultdict(list)
    with path.open(encoding='utf-8-sig', newline='') as source:
        reader = csv.DictReader(source)
        if not {'URL', 'label'}.issubset(reader.fieldnames or []):
            raise ValueError('PhiUSIIL URL and label required')
        for row in reader:
            census['raw_rows'] += 1
            label = row['label'].strip()
            if label not in ('0', '1'):
                census['invalid_rows'] += 1
                continue
            census['source_label_counts'][label] += 1
            try:
                canonical = normalize_url(row['URL'])
            except ValueError:
                census['invalid_rows'] += 1
                continue
            census['valid_rows'] += 1
            groups[canonical].append(1-int(label))
    rows = []
    for url, labels in sorted(groups.items()):
        if len(set(labels)) > 1:
            census['conflicting_urls_removed'] += 1
            census['conflicting_rows_removed'] += len(labels)
            continue
        census['duplicates_removed'] += len(labels)-1
        rows.append(Record(url, labels[0], registered_domain(url)))
    census.update(final_rows=len(rows), phishing_count=sum(r.label for r in rows),
                  benign_count=sum(r.label == 0 for r in rows), unique_domains=len({r.domain for r in rows}))
    return rows, census


def inherited_splits(rows):
    allocation = {}
    old_counts = {}
    for name in ('train', 'validation', 'test'):
        count = 0
        with (ROOT / 'data' / 'processed' / f'{name}.csv').open(encoding='utf-8', newline='') as source:
            for row in csv.DictReader(source):
                count += 1
                domain = row['registered_domain']
                if domain in allocation and allocation[domain] != name:
                    raise ValueError('V1 domain allocation contains overlap')
                allocation[domain] = name
        old_counts[name] = count
    splits = {name: [] for name in ('train', 'validation', 'test')}
    for row in rows:
        if row.domain not in allocation:
            raise ValueError('New domain lacks a frozen V1 allocation; explicit new split plan required')
        splits[allocation[row.domain]].append(row)
    overlaps = overlap_checks(splits)
    if any(overlaps.values()):
        raise ValueError('V2 domain overlap')
    census = {'method': 'exact inherited V1 registered-domain allocation', 'seed': SEED,
              'held_out_role': 'INTERNAL_REFERENCE_TEST', 'overlap_checks': overlaps,
              'splits': {name: {'count': len(part), 'domains': len({r.domain for r in part}),
                               'phishing': sum(r.label for r in part), 'benign': sum(r.label == 0 for r in part),
                               'row_count_change_from_v1': len(part)-old_counts[name]} for name, part in splits.items()},
              'domains_reallocated': 0, 'membership_change_reason': 'V2 canonicalization merges equivalent URLs before deduplication; domains retain their V1 split'}
    return splits, census


def saturation(p):
    return {'fraction': float(np.mean((p <= 1e-6) | (p >= 1-1e-6))),
            'exact_zero': int(np.sum(p == 0)), 'exact_one': int(np.sum(p == 1)),
            'score_percentiles': percentiles(p)}


def calibration(model, fit_rows, decision_x, decision_y):
    x, y = arrays(fit_rows)
    raw = model.predict_proba(decision_x)[:, 1]
    fit = np.clip(model.predict_proba(x)[:, 1], 1e-7, 1-1e-7)
    platt = LogisticRegression(C=1e6, max_iter=2000, random_state=42).fit(np.log(fit/(1-fit)).reshape(-1, 1), y)
    proposed = {'method': 'sigmoid_on_logit', 'slope': float(platt.coef_[0, 0]),
                'intercept': float(platt.intercept_[0]), 'epsilon': 1e-7}
    cp = calibrated_probability(raw, proposed)
    raw_brier, calibrated_brier = float(np.mean((raw-decision_y)**2)), float(np.mean((cp-decision_y)**2))
    adopt = (proposed['slope'] > 0 and raw_brier-calibrated_brier >= max(.0001, .01*raw_brier)
             and saturation(cp)['fraction'] <= saturation(raw)['fraction'] + .01)
    def reliability(p):
        result = []
        for i in range(10):
            mask = (p >= i/10) & ((p < (i+1)/10) if i < 9 else (p <= 1))
            result.append({'bin': [i/10, (i+1)/10], 'count': int(mask.sum()),
                           'mean_score': float(p[mask].mean()) if mask.any() else None,
                           'observed_phishing_fraction': float(decision_y[mask].mean()) if mask.any() else None})
        return result
    report = {'adopted_method': proposed['method'] if adopt else 'none', 'raw_brier': raw_brier,
              'candidate_sigmoid_brier': calibrated_brier, 'parameters': proposed if adopt else None,
              'candidate_parameters': proposed, 'adopted': bool(adopt),
              'raw_saturation': saturation(raw), 'candidate_saturation': saturation(cp),
              'raw_reliability_bins': reliability(raw), 'candidate_reliability_bins': reliability(cp),
              'fit_count': len(fit_rows), 'assessment_count': len(decision_y), 'policy': POLICY['calibration'],
              'isotonic': 'Not used: sigmoid comparison and portable compact parametric calibration suffice for this experiment'}
    return proposed if adopt else None, cp if adopt else raw, report


def operating(y, p, t):
    result = metrics(y, p, t)
    tn, fp = result['confusion_matrix'][0]
    fn, tp = result['confusion_matrix'][1]
    result.update(benign_escalated=fp, phishing_missed=fn, escalated_count=fp+tp,
                  total_escalation_percentage=(fp+tp)/len(y)*100)
    return result


def thresholds(y, p):
    points = threshold_tradeoffs(y, p)
    med = []
    for target in (.99, .995, .999):
        point = max((r for r in points if r['recall'] >= target), key=lambda r: r['threshold'])
        med.append({'target_recall': target, **operating(y, p, point['threshold'])})
    high_candidates = []
    for target in (.95, .975, .99, .995):
        subset = [r for r in points if r['precision'] >= target]
        point = min(subset, key=lambda r: r['threshold']) if subset else None
        high_candidates.append({'target_precision': target, 'attainable': point is not None,
                                **(operating(y, p, point['threshold']) if point else {})})
    medium = math.floor(med[1]['threshold']*1000)/1000
    for _ in range(10):
        if medium == 0 or np.min(np.abs(p-medium)) >= 1e-5:
            break
        medium = max(0., medium-.001)
    qualifying = [r for r in high_candidates if r['attainable'] and r['target_precision'] >= .99]
    high = None
    if qualifying:
        frontier = qualifying[-1]['threshold']
        high = max(.95, math.ceil(frontier*1000)/1000, medium+.001001)
        for _ in range(10):
            if high > 1 or np.min(np.abs(p-high)) >= 1e-5:
                break
            high += .001
        if high > 1 or high-medium < .001:
            high = None
    selected_high = operating(y, p, high) if high is not None else None
    supported = (high is not None and selected_high['precision'] >= .99 and
                 operating(y, p, medium)['recall'] >= .995)
    return {'threshold_medium': medium if supported else None, 'threshold_high': high if supported else None,
            'supported': bool(supported), 'minimum_gap': .001, 'medium_candidates': med,
            'high_candidates': high_candidates, 'medium_operating_point': operating(y, p, medium),
            'high_operating_point': selected_high, 'method': {'medium': POLICY['medium'], 'high': POLICY['high']},
            'validation_scope': 'decision subset only; not external or reference test',
            'reason': 'Ordered rounded validation-supported pair' if supported else 'THRESHOLD_DESIGN_UNRESOLVED'}


def predict(model, x, cal):
    return calibrated_probability(model.predict_proba(x)[:, 1], cal)


def route(p, medium, high):
    if medium is None or high is None:
        return None
    return np.where(p < medium, 0, np.where(p < high, 1, 2))


def invariance(model, cal, domains, medium, high):
    chosen = [d for d in sorted(domains) if not d.startswith('ip:')][:1000]
    if len(chosen) < 1000:
        raise ValueError('Need at least 1000 training domains for representation stress')
    forms = {'ROOT_TRAILING_SLASH_INVARIANCE': lambda d: f'https://{d}/',
             'HOST_CASE_INVARIANCE': lambda d: f'https://{d.upper()}',
             'FRAGMENT_INVARIANCE': lambda d: f'https://{d}/#invariance',
             'DEFAULT_PORT_INVARIANCE': lambda d: f'https://{d}:443/'}
    base_urls = [f'https://{d}' for d in chosen]
    x = np.asarray([extract_features(url) for url in base_urls], dtype=np.float32)
    base_p = predict(model, x, cal)
    results, total = {}, 0
    for name, transform in forms.items():
        urls = [transform(d) for d in chosen]
        canonical_diff = sum(normalize_url(a) != normalize_url(b) for a, b in zip(base_urls, urls))
        other = np.asarray([extract_features(url) for url in urls], dtype=np.float32)
        feature_diff = int(np.sum(np.any(x != other, axis=1)))
        p = predict(model, other, cal)
        routing_diff = int(np.sum(route(base_p, medium, high) != route(p, medium, high))) if medium is not None else None
        if routing_diff is not None:
            total += routing_diff
        results[name] = {'domain_count': len(chosen), 'canonical_disagreements': canonical_diff,
                         'feature_disagreements': feature_diff, 'maximum_probability_delta': float(np.max(np.abs(p-base_p))),
                         'routing_disagreements': routing_diff, 'pass': canonical_diff == 0 and feature_diff == 0 and routing_diff == 0}
    return {'domain_count': len(chosen), 'results': results, 'routing_disagreements': total if medium is not None else None,
            'all_pass': all(r['pass'] for r in results.values()), 'fixtures_have_no_training_labels': True}


def stress(model, cal, original, medium, high):
    # These snapshot helpers only load inert local strings; no downloads occur.
    phish, phish_census = clean_phishtank(original)
    tranco, tranco_census = clean_tranco(original, {r['domain'] for r in phish})
    results, samples = {}, {}
    for name, source in [('phishtank', phish), ('tranco', tranco)]:
        canonical = sorted({normalize_url(r['url']) for r in source})
        x = np.asarray([extract_features(url) for url in canonical], dtype=np.float32)
        p = predict(model, x, cal)
        routing = route(p, medium, high)
        counts = {label: int(np.sum(routing == i)) for i, label in enumerate(['LOW', 'MEDIUM', 'HIGH'])} if routing is not None else None
        rate = (counts['MEDIUM']+counts['HIGH'])/len(canonical) if counts else None
        results[name] = {'role': 'DEVELOPMENT_EXTERNAL_STRESS_SET', 'v1_cleaned_rows': len(source),
                         'v2_rows': len(canonical), 'v2_equivalence_duplicates_removed': len(source)-len(canonical),
                         'unique_domains': len({registered_domain(url) for url in canonical}), 'routing': counts,
                         'escalation_rate': rate, 'high_rate': counts['HIGH']/len(canonical) if counts else None,
                         'score_percentiles': percentiles(p),
                         'source_census_v1_exclusions': phish_census if name == 'phishtank' else tranco_census}
        samples[name] = canonical
        if name == 'tranco':
            alternatives = [url+'/' for url in canonical]
            alternative_x = np.asarray([extract_features(url) for url in alternatives], dtype=np.float32)
            p2 = predict(model, alternative_x, cal)
            results[name]['root_slash_canonical_disagreements'] = sum(normalize_url(a) != normalize_url(b) for a, b in zip(canonical, alternatives))
            results[name]['root_slash_feature_disagreements'] = int(np.sum(np.any(x != alternative_x, axis=1)))
            results[name]['root_slash_routing_disagreements'] = int(np.sum(route(p, medium, high) != route(p2, medium, high))) if counts else None
            results[name]['maximum_equivalent_root_probability_delta'] = float(np.max(np.abs(p-p2)))
            results[name]['label_semantics'] = 'POPULAR_DOMAIN_BENIGN_PROXY, not verified benign ground truth'
            results[name]['flag'] = ('SERIOUS_CONCERN' if rate is not None and rate > .10 else
                                      'OPERATIONAL_CONCERN' if rate is not None and rate > .05 else 'NO_RATE_FLAG')
        print('V2 development stress', name, {k: results[name][k] for k in ['v2_rows', 'routing', 'escalation_rate']}, flush=True)
    passed = (results['phishtank']['escalation_rate'] is not None and results['phishtank']['escalation_rate'] >= .95
              and results['tranco']['escalation_rate'] <= .05
              and results['tranco']['root_slash_routing_disagreements'] == 0)
    return {'passed': bool(passed), 'sets': results, 'no_external_training_or_tuning': True}, samples


def export(model, cal):
    graph = convert_sklearn(model, initial_types=[('features', FloatTensorType([None, FEATURE_COUNT]))],
                            options={id(model.named_steps['classifier']): {'zipmap': False}}, target_opset=17)
    graph.graph.initializer.extend([numpy_helper.from_array(np.asarray([1], dtype=np.int64), 'v2_class'),
                                   numpy_helper.from_array(np.asarray([1], dtype=np.int64), 'v2_axis')])
    name = graph.graph.output[1].name
    graph.graph.node.extend([helper.make_node('Gather', [name, 'v2_class'], ['v2_column'], axis=1),
                             helper.make_node('Squeeze', ['v2_column', 'v2_axis'], ['v2_raw'])])
    source = 'v2_raw'
    if cal:
        constants = {'v2_min': 1e-7, 'v2_max': 1-1e-7, 'v2_one': 1., 'v2_slope': cal['slope'], 'v2_intercept': cal['intercept']}
        graph.graph.initializer.extend(numpy_helper.from_array(np.asarray(value, dtype=np.float32), key) for key, value in constants.items())
        graph.graph.node.extend([helper.make_node('Clip', [source, 'v2_min', 'v2_max'], ['v2_clip']),
                                helper.make_node('Sub', ['v2_one', 'v2_clip'], ['v2_complement']),
                                helper.make_node('Div', ['v2_clip', 'v2_complement'], ['v2_odds']),
                                helper.make_node('Log', ['v2_odds'], ['v2_logit']),
                                helper.make_node('Mul', ['v2_logit', 'v2_slope'], ['v2_scaled']),
                                helper.make_node('Add', ['v2_scaled', 'v2_intercept'], ['v2_z']),
                                helper.make_node('Sigmoid', ['v2_z'], ['v2_calibrated'])])
        source = 'v2_calibrated'
    graph.graph.node.append(helper.make_node('Identity', [source], ['phishing_probability']))
    del graph.graph.output[:]
    graph.graph.output.append(helper.make_tensor_value_info('phishing_probability', TensorProto.FLOAT, [None]))
    onnx.checker.check_model(graph)
    return graph


def parity(model, cal, graph, sources, medium, high):
    urls, census = [], {}
    for name, values in sources.items():
        chosen = sorted(values, key=lambda url: hashlib.sha256(url.encode()).digest())[:50]
        urls.extend(chosen)
        census[name] = len(chosen)
    urls.extend(PARITY_URLS)
    x = np.asarray([extract_features(url) for url in urls], dtype=np.float32)
    py = predict(model, x, cal)
    session = ort.InferenceSession(graph.SerializeToString(), providers=['CPUExecutionProvider'])
    raw = session.run(['phishing_probability'], {'features': x})[0].astype(np.float64)
    delta = float(np.max(np.abs(raw-py)))
    disagreements = int(np.sum(route(raw, medium, high) != route(py, medium, high)))
    return {'url_count': len(urls), 'sources': census, 'invariance_fixture_count': len(PARITY_URLS),
            'maximum_probability_delta': delta, 'routing_disagreements': disagreements,
            'raw_min': float(raw.min()), 'raw_max': float(raw.max()),
            'raw_overshoot_count': int(np.sum((raw < 0) | (raw > 1))),
            'probability_tolerance': 1e-5, 'passed': len(urls) >= 100 and delta <= 1e-5 and disagreements == 0,
            'inference_boundary_policy': 'Clip returned probability to [0,1] at API only; graph/report raw scores remain unchanged'}


def main():
    artifacts, reports = ROOT / 'artifacts', ROOT / 'reports'
    lock = reports / 'v2_reference_test_lock.json'
    if lock.exists():
        raise ValueError('V2 reference already evaluated/frozen; no repeated tuning against the same held-out allocation')
    manifest_path = reports / 'v1_frozen_manifest_for_v2.json'
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    if any(sha(ROOT/name) != value for name, value in manifest['before'].items()):
        raise ValueError('Frozen V1 file hash mismatch')
    if not (reports / 'V1_FEATURE_BIAS_AUDIT.md').is_file():
        raise ValueError('Run V1 source/feature audit before V2')
    write_json(reports / 'v2_selection_policy.json', POLICY)
    write_json(artifacts / 'feature_schema_v2.json', feature_schema())
    suite = unittest.defaultTestLoader.discover(str(ROOT / 'tests_v2'))
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    write_json(reports / 'v2_contract_tests.json', {'tests_run': result.testsRun, 'failures': len(result.failures),
               'errors': len(result.errors), 'passed': result.wasSuccessful()})
    if not result.wasSuccessful():
        raise ValueError('V2 contract tests failed')
    rows, census = load_v2_dataset(ROOT / 'data' / 'raw' / 'PhiUSIIL_Phishing_URL_Dataset.csv')
    splits, split_census = inherited_splits(rows)
    write_processed(splits, ROOT / 'data' / 'processed_v2')
    write_json(reports / 'data_census_v2.json', census)
    write_json(reports / 'split_census_v2.json', split_census)
    print('V2 census', json.dumps(census), flush=True)
    fit_rows, decision_rows = grouped_partition(splits['validation'], (.5, .5))
    train_x, train_y = arrays(splits['train'])
    decision_x, decision_y = arrays(decision_rows)
    candidates, models = [], {}
    for c in POLICY['C_grid']:
        model = Pipeline([('scaler', StandardScaler()), ('classifier', LogisticRegression(C=c, max_iter=2000, random_state=42))])
        start = time.perf_counter()
        model.fit(train_x, train_y)
        p = model.predict_proba(decision_x)[:, 1]
        item = {'C': c, 'metrics': metrics(decision_y, p), 'saturation': saturation(p),
                'training_seconds': time.perf_counter()-start}
        candidates.append(item)
        models[c] = model
        print('V2 candidate', json.dumps(item), flush=True)
    best_ap = max(r['metrics']['pr_auc'] for r in candidates)
    best_brier = min(r['metrics']['brier_score'] for r in candidates)
    best_fpr = min(r['metrics']['false_positive_rate'] for r in candidates)
    best_recall = max(r['metrics']['recall'] for r in candidates)
    eligible = [r for r in candidates if r['metrics']['pr_auc'] >= best_ap-.002 and
                r['metrics']['brier_score'] <= best_brier+.005 and r['metrics']['false_positive_rate'] <= best_fpr+.005
                and r['metrics']['recall'] >= best_recall-.005]
    chosen = min(eligible, key=lambda r: (r['saturation']['fraction'], r['C'])) if eligible else min(candidates, key=lambda r: (-r['metrics']['pr_auc'], r['C']))
    model = models[chosen['C']]
    cal, decision_p, calibration_report = calibration(model, fit_rows, decision_x, decision_y)
    selected_thresholds = thresholds(decision_y, decision_p)
    medium, high = selected_thresholds['threshold_medium'], selected_thresholds['threshold_high']
    print('V2 frozen decision', json.dumps({'C': chosen['C'], 'calibration': calibration_report['adopted_method'],
          'medium': medium, 'high': high}), flush=True)
    write_json(reports / 'validation_metrics_v2.json', candidates)
    write_json(reports / 'validation_thresholds_v2.json', selected_thresholds)
    invariant = invariance(model, cal, {r.domain for r in splits['train']}, medium, high)
    write_json(reports / 'v2_representation_stress.json', invariant)
    meta = {'model_name': 'logistic_regression', 'model_version': 'phishsense-url-v2', 'schema_version': 'url-v2',
            'feature_count': FEATURE_COUNT, 'feature_schema_sha256': sha(artifacts / 'feature_schema_v2.json'),
            'selected_C': chosen['C'], 'selection_policy': POLICY, 'calibration_method': calibration_report['adopted_method'],
            'calibration': calibration_report, 'calibration_parameters': cal, 'threshold_medium': medium, 'threshold_high': high,
            'threshold_selection': selected_thresholds, 'dataset_census': census, 'split_census': split_census,
            'validation_roles': {'calibration_fit_count': len(fit_rows), 'decision_count': len(decision_rows),
                                 'domain_overlap': len({r.domain for r in fit_rows} & {r.domain for r in decision_rows})},
            'invariance': invariant, 'created_at_utc': datetime.now(timezone.utc).isoformat(),
            'fresh_external_test_required': True, 'android_deployment': 'HOLD', 'python': platform.python_version()}
    joblib.dump({'model': model, 'calibration': cal, 'schema_version': 'url-v2'}, artifacts / 'phishsense_url_v2.joblib')
    write_json(artifacts / 'model_metadata_v2.json', meta)
    write_json(lock, {'status': 'frozen_before_reference_predictions', 'frozen_metadata': meta,
                     'model_joblib_sha256': sha(artifacts / 'phishsense_url_v2.joblib'), 'evaluation_plan': 'one internal reference evaluation; no tuning after results'})
    test_x, test_y = arrays(splits['test'])
    test_p = predict(model, test_x, cal)
    reference = {'role': 'INTERNAL_REFERENCE_TEST; V1 allocation previously observed', 'evaluation_count': 1,
                 'binary_at_0_5': metrics(test_y, test_p),
                 'medium_operating_point': operating(test_y, test_p, medium) if medium is not None else None,
                 'high_operating_point': operating(test_y, test_p, high) if high is not None else None}
    write_json(reports / 'internal_reference_metrics_v2.json', reference)
    # No selection/fit/threshold code is executed below this point.
    original, _ = load_original_domains()
    development, sources = stress(model, cal, original, medium, high)
    write_json(reports / 'development_external_metrics_v2.json', development)
    val_x, val_y = arrays(splits['validation'])
    val_p = predict(model, val_x, cal)
    distributions = {'PhiUSIIL_validation_benign': percentiles(val_p[val_y == 0]),
                     'PhiUSIIL_validation_phishing': percentiles(val_p[val_y == 1]),
                     'Tranco_proxy': development['sets']['tranco']['score_percentiles'],
                     'PhishTank_phishing': development['sets']['phishtank']['score_percentiles']}
    meta.update(internal_reference_metrics=reference, development_external_stress=development,
                source_score_distributions=distributions, onnx_export='NOT_EXPORTED_DEVELOPMENT_HOLD', onnx_parity=None)
    if development['passed'] and invariant['all_pass'] and selected_thresholds['supported']:
        graph = export(model, cal)
        py_sources = {'PhiUSIIL_validation': [r.url for r in splits['validation']], **sources}
        check = parity(model, cal, graph, py_sources, medium, high)
        meta['onnx_parity'] = check
        if check['passed']:
            helper.set_model_props(graph, {'schema_version': 'url-v2', 'feature_count': str(FEATURE_COUNT),
                                          'model_version': 'phishsense-url-v2', 'feature_schema_sha256': meta['feature_schema_sha256']})
            onnx.save_model(graph, artifacts / 'phishsense_url_v2.onnx')
            meta.update(onnx_export='SUCCESS', onnx_model_sha256=sha(artifacts / 'phishsense_url_v2.onnx'),
                        model_size_bytes=(artifacts / 'phishsense_url_v2.onnx').stat().st_size)
        else:
            meta['onnx_export'] = 'NOT_EXPORTED_PARITY_HOLD'
    meta['verdict'] = ('V2_DEVELOPMENT_STRESS_PASSED_FRESH_EXTERNAL_REQUIRED' if meta['onnx_export'] == 'SUCCESS' else 'V2_HOLD')
    manifest['after'] = {name: sha(ROOT/name) for name in manifest['before']}
    manifest['all_preserved'] = manifest['before'] == manifest['after']
    if not manifest['all_preserved']:
        raise ValueError('V1 preservation failed')
    write_json(manifest_path, manifest)
    write_json(artifacts / 'model_metadata_v2.json', meta)
    sections = [('Frozen pre-training policy', POLICY), ('Dataset census', census), ('Exact inherited split census', split_census),
                ('Validation-only C grid', candidates), ('Validation calibration', calibration_report),
                ('Validation thresholds', selected_thresholds), ('Representation stress BEFORE external evaluation', invariant),
                ('INTERNAL_REFERENCE_TEST (not pristine external benchmark)', reference),
                ('Previously observed DEVELOPMENT EXTERNAL STRESS SETS', development),
                ('Source score distributions', distributions), ('Conditional ONNX export', {'status': meta['onnx_export'], 'parity': meta['onnx_parity']}),
                ('V1 preservation', manifest)]
    lines = ['# PhishSense URL ML V2 report', '', f"**{meta['verdict']}**. Android remains HOLD; fresh unseen external validation is required.", '',
             'V1 is preserved as a research baseline. V2 uses only PhiUSIIL URL and original label for fitting; no fabricated labels or equivalent-row augmentation.',
             'The unchanged V1 domain allocation is reused after V2 normalization-before-deduplication. The reference set was already observed during V1 and is not pristine.',
             'Validation is divided into domain-disjoint calibration-fit and decision subsets; TRAIN alone fits each classifier/scaler.',
             'C, calibration and thresholds are frozen before reference/stress results. The previously observed PhishTank/Tranco snapshots influenced representation diagnosis, not fitting or threshold selection.',
             'Root empty and / canonicalize to empty; default ports disappear; non-default ports, meaningful paths/queries/percent encoding and HTTP/HTTPS distinction remain.',
             'url-v2 has 37 features. Whole-URL slash_count becomes path_slash_count; colon_count is removed. :// is excluded from punctuation ratios, counts, tokens and body entropy.', '',
             '## Exact features', '']
    lines += [f"{i+1}. `{item['name']}`: {item['definition']}" for i, item in enumerate(feature_schema()['features'])]
    for title, value in sections:
        lines += ['', f'## {title}', '', '```json', json.dumps(value, indent=2), '```']
    lines += ['', '## Limitations', '',
              'Tranco is a popular-domain proxy, not ground-truth benign. Its root-only inputs do not validate legitimate deep links. PhiUSIIL still has class/source imbalances beyond formatting.',
              'Threshold recall/precision targets are empirical, not population guarantees. MEDIUM 99.5% is the declared workload compromise; all higher/lower target tradeoffs are recorded.',
              'No reference/external results were used to revise C, calibration, definitions or thresholds. A development HOLD is reported honestly; ONNX is exported only after the declared development gates pass.',
              'ONNX raw numerical overshoot is reported; only inference API return values may be clipped. No Android latency or production generalization is claimed.', '']
    (reports / 'URL_ML_V2_REPORT.md').write_text('\n'.join(lines), encoding='utf-8')
    bias_lines = ['# V2 source bias audit', '', f"**{meta['verdict']}**", '',
                  'Both HTTPS root spellings have identical canonical URLs, vectors and routes. Tranco rows use the original V1 exclusion sample and are not fresh final tests.',
                  'No PhishTank or Tranco row entered fitting/calibration/model or threshold selection.', '',
                  '## Score distributions', '', '```json', json.dumps(distributions, indent=2), '```', '',
                  '## Development stress census and routing', '', '```json', json.dumps(development, indent=2), '```', '',
                  '## Representation invariance', '', '```json', json.dumps(invariant, indent=2), '```', '',
                  'The V1 proxy escalation rate was 99.9989%. Compare the measured V2 rate above; a large reduction repairs the catastrophic formatting response but does not establish unbiased generalization.',
                  'HTTP usage, root-only benign collection, token/hostname distributions and popular-domain selection can still carry source associations. These are limitations, not independently isolated causes.',
                  'Tranco proxy rates are operational stress diagnostics, not definitive FPR. Strong phishing recall alone cannot establish usable selectivity.', '']
    (reports / 'V2_SOURCE_BIAS_AUDIT.md').write_text('\n'.join(bias_lines), encoding='utf-8')
    (reports / 'FRESH_EXTERNAL_TEST_REQUIRED.md').write_text(
        '# Fresh external test required\n\nV1 diagnosis exposed both existing external snapshots, so they are DEVELOPMENT EXTERNAL STRESS SETS for V2. '
        'They are not fresh final generalization benchmarks. A new unseen, independently collected external dataset/snapshot is required.\n\n'
        'Freeze the model, schema, calibration, thresholds and acceptance plan before acquiring/scoring the fresh test. '
        'Include independently verified benign URLs with diverse meaningful paths/queries as well as phishing, preserve domain/campaign/source provenance, and exclude all development domains. '
        'Do not tune against its outcomes; any subsequent model change requires another genuinely unseen evaluation.\n\n'
        'No new source is downloaded in this task. Android integration remains HOLD until V2 source-bias repair and a fresh external validation both pass.\n', encoding='utf-8')
    print('V2 completed', json.dumps({'verdict': meta['verdict'], 'C': chosen['C'], 'calibration': meta['calibration_method'],
          'threshold_medium': medium, 'threshold_high': high, 'reference_metrics': reference['binary_at_0_5'],
          'onnx_export': meta['onnx_export'], 'parity': meta['onnx_parity'], 'V1_preserved': manifest['all_preserved']}), flush=True)


if __name__ == '__main__':
    main()

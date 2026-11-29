"""Read-only frozen V4 inference for the explicitly authorized research comparison."""
import hashlib
import json
from pathlib import Path
import sys

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))
MODEL_SHA = '32f1ff9caab1fced99f8769cb6de5078da3863a6f1a142b65155aed65529675a'
SCHEMA_SHA = 'a8fbbe8f8b4bd5f617c24ee1e0a97eae1c1b7848904450737f8832b65be2d614'
NOTICE = ('Experimental research model: V4 failed external legitimate deep-link validation. '
          'Its output is not a reliable safety verdict and does not control alerts or backend escalation.')


def compare_url(raw_url):
    # This module never imports training/validation entry points or reads datasets.
    import joblib
    import numpy as np
    import sklearn
    from sklearn.linear_model import LogisticRegression
    from ml.src.features_v3 import extract_features, FEATURE_NAMES
    from ml.src.url_normalizer_v2 import normalize_url

    if not isinstance(raw_url, str) or not raw_url.strip() or len(raw_url) > 8192:
        raise ValueError('Enter one URL of at most 8192 characters.')
    canonical = normalize_url(raw_url)
    artifacts = PROJECT / 'ml/artifacts'
    model_path = artifacts / 'phishsense_url_v4.joblib'
    schema_path = artifacts / 'feature_schema_v4.json'
    if (hashlib.sha256(model_path.read_bytes()).hexdigest() != MODEL_SHA
            or hashlib.sha256(schema_path.read_bytes()).hexdigest() != SCHEMA_SHA):
        raise RuntimeError('Frozen model or schema verification failed.')
    if sklearn.__version__ != '1.7.2':
        raise RuntimeError('Research inference needs the original scikit-learn 1.7.2 environment.')
    schema = json.loads(schema_path.read_text(encoding='utf-8'))
    bundle = joblib.load(model_path)  # Trusted local artifact, verified before deserialization.
    indices = bundle['retained_v3_indices']
    model = bundle['model']
    classifier = model.named_steps['classifier']
    if (bundle['schema_version'] != 'url-v4' or bundle['calibration'] is not None
            or len(indices) != 30 or model.n_features_in_ != 30
            or not isinstance(classifier, LogisticRegression) or classifier.C != 1.0
            or list(model.classes_) != [0, 1]
            or [FEATURE_NAMES[i] for i in indices] != schema['feature_order']):
        raise RuntimeError('Frozen V4 inference contract did not match.')
    full = np.asarray(extract_features(canonical), dtype=np.float32)
    x = full[np.asarray(indices)][None, :]
    probability = float(model.predict_proba(x)[0, 1])
    if not np.isfinite(probability) or not 0 <= probability <= 1:
        raise RuntimeError('Frozen model did not return a finite output.')
    medium, high = .1629, .6888
    band = 'HIGH' if probability >= high else 'MEDIUM' if probability >= medium else 'LOW'
    return {
        'status': 'COMPLETE', 'researchOnly': True, 'controlsProtection': False,
        'modelVersion': 'phishsense-url-v4', 'modelType': 'Logistic Regression',
        'featureCount': 30, 'calibration': 'NONE', 'validationStatus': 'FROZEN_FAILED_EXTERNAL',
        'canonicalUrl': canonical, 'modelOutput': probability, 'researchBand': band,
        'thresholdMedium': medium, 'thresholdHigh': high,
        'notice': NOTICE, 'modelSha256': MODEL_SHA, 'schemaSha256': SCHEMA_SHA,
        'executionLocation': 'backend',
        'features': [{'name': name, 'value': float(value)} for name, value in zip(schema['feature_order'], x[0])],
    }


def main():
    try:
        request = json.loads(sys.stdin.read(65537))
        result = compare_url(request.get('url'))
    except (ValueError, TypeError, AttributeError):
        result = {'status': 'INVALID_URL', 'researchOnly': True, 'controlsProtection': False,
                  'detail': 'Enter one valid HTTP(S) URL. Spaces and malformed escapes are not supported.'}
    except Exception:
        result = {'status': 'UNAVAILABLE', 'researchOnly': True, 'controlsProtection': False,
                  'detail': 'Frozen research inference is unavailable. Check the original ML environment and artifact hashes.'}
    print(json.dumps(result, allow_nan=False))


if __name__ == '__main__':
    main()

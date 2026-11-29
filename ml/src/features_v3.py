"""V3 changes data provenance only; the frozen V2 extractor is reused verbatim."""
import json
from pathlib import Path
from .features_v2 import FEATURE_COUNT, FEATURE_NAMES, extract_features

SCHEMA_VERSION = 'url-v3'

def feature_schema():
    schema = json.loads((Path(__file__).resolve().parents[1] / 'artifacts/feature_schema_v2.json').read_text())
    assert schema['feature_order'] == list(FEATURE_NAMES) and schema['feature_count'] == FEATURE_COUNT == 37
    schema['schema_version'] = SCHEMA_VERSION
    schema['provenance'] = {'parent': 'url-v2', 'experiment': 'multi-source training',
                            'feature_definitions_changed': False, 'implementation': 'frozen features_v2.extract_features'}
    return schema

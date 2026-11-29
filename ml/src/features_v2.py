"""Frozen component-aware 37-feature url-v2 contract."""
import ipaddress
import math
import re
from urllib.parse import urlsplit

from .features import FEATURE_DEFINITIONS as V1_DEFINITIONS, SUSPICIOUS_TOKENS, entropy
from .url_normalizer_v2 import NORMALIZATION_RULES, normalize_url

SCHEMA_VERSION = 'url-v2'
BODY = 'authority + canonical path + optional ?query, excluding scheme and :// syntax'
_CHANGES = {
    'path_length': 'Unicode code points in canonical path; equivalent roots have empty path and length 0.',
    'has_explicit_port': '1 for a retained non-default explicit port; default HTTP 80/HTTPS 443 ports normalize away.',
    'digit_ratio': f'ASCII digits in {BODY} / its code-point length.',
    'special_char_ratio': f'Non-ASCII-alphanumeric code points in {BODY} / its code-point length.',
    'url_entropy': f'Shannon entropy in bits over {BODY}, case sensitive.',
    'max_token_length': f'Maximum token length in {BODY}, tokenized [A-Za-z0-9]+; scheme excluded.',
    'average_token_length': f'Mean token length in {BODY}, tokenized [A-Za-z0-9]+; scheme excluded.',
    'suspicious_token_count': 'Occurrences of complete lowercased ASCII tokens in authority/path/query only using frozen 26-token vocabulary; repetitions counted.',
    'suspicious_token_ratio': 'Suspicious token occurrences / authority-path-query token count; scheme excluded.',
    'repeated_character_run_max': f'Longest case-sensitive consecutive identical-code-point run in {BODY}.',
    'encoded_character_count': 'Count of literal percent-hex-hex escapes in authority/path/query; no decoding.',
    'path_to_url_length_ratio': 'Canonical meaningful path length / canonical URL length; roots have 0.',
}
DEFINITIONS = []
for name, definition in V1_DEFINITIONS:
    if name == 'colon_count':
        continue
    if name == 'slash_count':
        DEFINITIONS.append(('path_slash_count', 'Literal slashes in parsed canonical path ONLY; scheme syntax excluded; equivalent root paths are empty so count 0.'))
    elif name.endswith('_count') and name in ('dot_count', 'hyphen_count', 'underscore_count', 'digit_count', 'at_count', 'question_count', 'equals_count', 'ampersand_count', 'percent_count'):
        DEFINITIONS.append((name, definition.replace('the canonical URL', BODY)))
    else:
        DEFINITIONS.append((name, _CHANGES.get(name, definition)))
FEATURE_NAMES = tuple(name for name, _ in DEFINITIONS)
FEATURE_COUNT = len(FEATURE_NAMES)


def extract_features(url):
    canonical = normalize_url(url)
    parsed = urlsplit(canonical)
    host, path, query = parsed.hostname, parsed.path, parsed.query
    body = canonical.split('://', 1)[1]
    try:
        ipaddress.ip_address(host)
        is_ip = True
    except ValueError:
        is_ip = False
    tokens = re.findall(r'[A-Za-z0-9]+', body)
    suspicious = sum(token.lower() in SUSPICIOUS_TOKENS for token in tokens)
    digits = sum('0' <= char <= '9' for char in body)
    special = sum(not ('a' <= c <= 'z' or 'A' <= c <= 'Z' or '0' <= c <= '9') for c in body)
    run_max, run, previous = 0, 0, None
    for char in body:
        run = run + 1 if char == previous else 1
        run_max, previous = max(run_max, run), char
    values = [len(canonical), len(host), len(path), len(query),
              body.count('.'), body.count('-'), body.count('_'), path.count('/'),
              digits, body.count('@'), body.count('?'), body.count('='), body.count('&'), body.count('%'),
              digits/len(body), special/len(body), host.count('.'), host.count('-'),
              sum('0' <= c <= '9' for c in host), 0 if is_ip else max(len(host.split('.'))-2, 0),
              sum(bool(part) for part in path.split('/')), sum(bool(part) for part in query.split('&')),
              entropy(body), entropy(host), max(map(len, tokens), default=0),
              sum(map(len, tokens))/len(tokens) if tokens else 0, int(is_ip),
              int(any(label.startswith('xn--') for label in host.split('.'))),
              int(parsed.scheme == 'http'), int(parsed.port is not None), suspicious,
              suspicious/len(tokens) if tokens else 0, run_max,
              len(re.findall(r'%[0-9a-fA-F]{2}', body)),
              len(host)/len(canonical), len(path)/len(canonical), len(query)/len(canonical)]
    result = [float(value) for value in values]
    if len(result) != FEATURE_COUNT or not all(math.isfinite(value) for value in result):
        raise ValueError('url-v2 feature contract violation')
    return result


def feature_schema():
    return {'schema_version': SCHEMA_VERSION, 'feature_count': FEATURE_COUNT, 'input_dtype': 'float32',
            'length_unit': 'Unicode code points, not UTF-16 length', 'feature_order': list(FEATURE_NAMES),
            'features': [{'index': i, 'name': name, 'definition': definition} for i, (name, definition) in enumerate(DEFINITIONS)],
            'normalization_rules': NORMALIZATION_RULES, 'canonical_root_path': 'empty',
            'suspicious_token_vocabulary': list(SUSPICIOUS_TOKENS),
            'tokenization': '[A-Za-z0-9]+ on scheme-excluded authority/path/query; lowercased for vocabulary matching; no percent decoding',
            'removed_v1_features': ['slash_count', 'colon_count'], 'added_v2_features': ['path_slash_count'],
            'scheme_syntax_policy': ':// excluded from counts, punctuation ratio, entropy and tokens; scheme is separately represented by uses_http_not_https',
            'domain_grouping': 'Frozen offline PSL via tldextract 5.1.2 including PRIVATE, used only for splits/exclusions'}

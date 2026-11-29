"""url-v2 root/default-port equivalence; V1 stays untouched."""
from urllib.parse import urlsplit, urlunsplit

from .url_normalizer import normalize_url as normalize_v1

NORMALIZATION_RULES = [
    'Use frozen V1 validation: HTTP(S), trimmed whitespace, IDNA2003, lowercase host, compressed IP, no network.',
    'Remove fragment and empty query marker; retain meaningful path/query and percent-escape spelling without decoding.',
    'Root path empty and / normalize to the EMPTY path, including roots with a query.',
    'Remove HTTPS port 443 and HTTP port 80; preserve numeric non-default ports and userinfo.',
    'HTTP and HTTPS remain distinct; no path case folding, slash collapsing, dot-segment rewriting or percent decoding.',
    'Reject malformed inputs using the frozen 65536 Unicode-code-point V1 validation limit.',
]


def normalize_url(value):
    parsed = urlsplit(normalize_v1(value))
    authority = parsed.netloc
    if (parsed.scheme == 'https' and parsed.port == 443) or (parsed.scheme == 'http' and parsed.port == 80):
        authority = authority.rsplit(':', 1)[0]
    path = '' if parsed.path == '/' else parsed.path
    return urlunsplit((parsed.scheme, authority, path, parsed.query, ''))


def try_normalize_url(value):
    try:
        return normalize_url(value)
    except ValueError:
        return None

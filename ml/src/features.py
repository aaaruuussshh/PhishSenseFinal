"""Frozen url-v1 feature contract; Unicode code-point counts, float32 model input."""
import ipaddress
import math
import re
from collections import Counter
from urllib.parse import urlsplit

from .url_normalizer import NORMALIZATION_RULES, normalize_url

SCHEMA_VERSION = "url-v1"
SUSPICIOUS_TOKENS = (
    "login", "signin", "verify", "verification", "secure", "account", "update",
    "confirm", "password", "credential", "billing", "wallet", "recover",
    "authentication", "auth", "support", "bank", "payment", "unlock", "suspended",
    "limited", "security", "webscr", "bonus", "gift", "prize",
)
FEATURE_DEFINITIONS = (
    ("url_length", "Unicode code points in canonical URL including scheme and authority."),
    ("hostname_length", "Code points in canonical ASCII hostname excluding IPv6 brackets, userinfo, and port."),
    ("path_length", "Code points in raw preserved path, including slashes and percent escapes."),
    ("query_length", "Code points in raw preserved query, excluding the leading ?."),
    *((name + "_count", "ASCII digits 0-9 in the canonical URL." if name == "digit" else f"Occurrences of literal {char!r} in the canonical URL.") for name, char in (
        ("dot", "."), ("hyphen", "-"), ("underscore", "_"), ("slash", "/"),
        ("digit", "ASCII digits 0-9"), ("at", "@"), ("question", "?"),
        ("equals", "="), ("ampersand", "&"), ("percent", "%"), ("colon", ":"))),
    ("digit_ratio", "ASCII digit count / canonical URL length."),
    ("special_char_ratio", "Count of non-ASCII-alphanumeric code points / canonical URL length."),
    ("hostname_dot_count", "Literal dots in canonical hostname."),
    ("hostname_hyphen_count", "Literal hyphens in canonical hostname."),
    ("hostname_digit_count", "ASCII digits in canonical hostname."),
    ("subdomain_depth", "Lexical max(host label count - 2, 0); 0 for IP hosts. Not PSL-derived."),
    ("path_depth", "Nonempty slash-delimited raw path segments."),
    ("query_parameter_count", "Nonempty ampersand-delimited raw query segments (duplicates counted)."),
    ("url_entropy", "Shannon entropy in bits over canonical URL code points; 0 for empty."),
    ("hostname_entropy", "Shannon entropy in bits over canonical hostname code points."),
    ("max_token_length", "Maximum length of tokens split on non-ASCII-alphanumeric characters; 0 if none."),
    ("average_token_length", "Mean token length under the same tokenization; 0 if none."),
    ("has_ip_hostname", "1 if hostname is valid IPv4 or IPv6, otherwise 0."),
    ("has_punycode", "1 if any hostname label begins with xn--, otherwise 0."),
    ("uses_http_not_https", "1 for canonical http scheme; 0 for https."),
    ("has_explicit_port", "1 if an explicit numeric port was preserved, including default ports."),
    ("suspicious_token_count", "Occurrences of complete lowercased ASCII tokens in the fixed vocabulary. Repetitions count."),
    ("suspicious_token_ratio", "Suspicious token occurrences / total tokens, including scheme tokens."),
    ("repeated_character_run_max", "Longest case-sensitive consecutive identical-code-point run in canonical URL."),
    ("encoded_character_count", "Number of literal percent-hex-hex sequences; no decoding is performed."),
    ("hostname_to_url_length_ratio", "Canonical hostname length / canonical URL length."),
    ("path_to_url_length_ratio", "Preserved raw path length / canonical URL length."),
    ("query_to_url_length_ratio", "Preserved raw query length / canonical URL length."),
)
FEATURE_NAMES = tuple(name for name, _ in FEATURE_DEFINITIONS)
FEATURE_COUNT = len(FEATURE_NAMES)
_SUSPICIOUS = frozenset(SUSPICIOUS_TOKENS)


def entropy(text: str) -> float:
    if not text:
        return 0.0
    return -sum((count / len(text)) * math.log2(count / len(text)) for count in Counter(text).values())


def extract_features(url: str) -> list[float]:
    canonical = normalize_url(url)
    parsed = urlsplit(canonical)
    host, path, query = parsed.hostname, parsed.path, parsed.query
    try:
        ipaddress.ip_address(host)
        is_ip = True
    except ValueError:
        is_ip = False
    tokens = re.findall(r"[a-zA-Z0-9]+", canonical)
    suspicious = sum(token.lower() in _SUSPICIOUS for token in tokens)
    digits = sum("0" <= char <= "9" for char in canonical)
    special = sum(not ("a" <= char <= "z" or "A" <= char <= "Z" or "0" <= char <= "9") for char in canonical)
    run_max, run, previous = 0, 0, None
    for char in canonical:
        run = run + 1 if char == previous else 1
        run_max = max(run_max, run)
        previous = char
    values = [
        len(canonical), len(host), len(path), len(query),
        canonical.count("."), canonical.count("-"), canonical.count("_"), canonical.count("/"),
        digits, canonical.count("@"), canonical.count("?"), canonical.count("="),
        canonical.count("&"), canonical.count("%"), canonical.count(":"),
        digits / len(canonical), special / len(canonical),
        host.count("."), host.count("-"), sum("0" <= c <= "9" for c in host),
        0 if is_ip else max(len(host.split(".")) - 2, 0),
        sum(bool(segment) for segment in path.split("/")),
        sum(bool(segment) for segment in query.split("&")),
        entropy(canonical), entropy(host), max(map(len, tokens), default=0),
        sum(map(len, tokens)) / len(tokens) if tokens else 0,
        int(is_ip), int(any(label.startswith("xn--") for label in host.split("."))),
        int(parsed.scheme == "http"), int(parsed.port is not None), suspicious,
        suspicious / len(tokens) if tokens else 0, run_max,
        len(re.findall(r"%[0-9a-fA-F]{2}", canonical)),
        len(host) / len(canonical), len(path) / len(canonical), len(query) / len(canonical),
    ]
    result = [float(value) for value in values]
    if len(result) != FEATURE_COUNT or not all(math.isfinite(value) for value in result):
        raise ValueError("Feature contract violation")
    return result


def feature_schema() -> dict:
    return {
        "schema_version": SCHEMA_VERSION, "feature_count": FEATURE_COUNT,
        "input_dtype": "float32", "length_unit": "Unicode code points (Kotlin codePointCount; not UTF-16 length)",
        "feature_order": list(FEATURE_NAMES),
        "features": [{"index": index, "name": name, "definition": definition}
                     for index, (name, definition) in enumerate(FEATURE_DEFINITIONS)],
        "suspicious_token_vocabulary": list(SUSPICIOUS_TOKENS),
        "normalization_rules": NORMALIZATION_RULES,
        "tokenization": "[A-Za-z0-9]+; lowercased for vocabulary matching; no percent decoding",
        "domain_grouping": "Offline bundled PSL via pinned tldextract, including PRIVATE section; used only for splits.",
    }

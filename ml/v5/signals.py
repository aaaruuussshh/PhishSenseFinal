"""Raw-URL signals for comparing V5 research models."""

import re
from urllib.parse import urlsplit, urlunsplit

from ml.src.dataset import _PSL
from ml.src.features_v3 import FEATURE_NAMES, extract_features


DIGITS = re.compile(r"[0-9]+")
ALPHABETIC = re.compile(r"[a-z]+", re.ASCII | re.I)
DOMAIN_IN_PATH = re.compile(r"(?i)(?:^|[=/])(?:[a-z0-9-]+\.)+[a-z]{2,12}(?:[/=&:]|$)")
UUID = re.compile(r"(?i)(?:^|/)[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}(?:/|$)")
HEX_SEGMENT = re.compile(r"(?i)(?:^|/)[a-f0-9]{18,}(?:/|$)")

EXTRA_NAMES = (
    "registrant_length", "registrant_digit_fraction", "registrant_dash_count",
    "registrant_digit_runs", "suffix_labels", "suffix_is_private",
    "subdomain_labels", "subdomain_character_count", "subdomain_digit_count",
    "subdomain_dash_count", "has_www_prefix", "registrant_is_only_digits",
    "path_longest_segment", "path_numeric_segments", "path_alphabetic_words",
    "last_segment_length", "last_segment_has_extension", "letters_in_percent_encoding",
    "path_embedded_domain", "path_uuid_segment", "path_hex_segment", "path_trailing_slash",
    "registrant_token_in_path", "registrant_length_to_host_ratio",
)
EXPANDED_NAMES = FEATURE_NAMES + EXTRA_NAMES


def expanded_features(url):
    parts = urlsplit(url)
    host, path = parts.hostname, parts.path
    psl = _PSL(host)
    registrant = psl.domain
    subdomain = psl.subdomain.removeprefix("www.") if psl.subdomain != "www" else ""
    segments = [segment for segment in path.split("/") if segment]
    final = segments[-1] if segments else ""
    legacy = extract_features(urlunsplit(("https", parts.netloc, path, "", "")))
    extras = [
        len(registrant), sum(char.isdigit() for char in registrant) / max(len(registrant), 1),
        registrant.count("-"), len(DIGITS.findall(registrant)), psl.suffix.count(".") + bool(psl.suffix),
        int(psl.is_private), len(subdomain.split(".")) if subdomain else 0, len(subdomain),
        sum(char.isdigit() for char in subdomain), subdomain.count("-"), host.startswith("www."),
        registrant.isdigit(), max(map(len, segments), default=0), sum(segment.isdigit() for segment in segments),
        len(ALPHABETIC.findall(path)), len(final), "." in final,
        len(re.findall(r"%[0-9a-fA-F]{2}", path)),
        bool(DOMAIN_IN_PATH.search(path)), bool(UUID.search(path)), bool(HEX_SEGMENT.search(path)),
        path.endswith("/"), len(registrant) >= 3 and registrant.lower() in path.lower(), len(registrant) / len(host),
    ]
    return legacy + extras


def lexical_components(url):
    parts = urlsplit(url)
    host = parts.hostname.removeprefix("www.")
    psl = _PSL(host)
    path = parts.path.lower()
    return tuple(DIGITS.sub("0", item) for item in (host, f"{psl.domain}.{psl.suffix} {path}", path))

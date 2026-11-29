"""Deterministic, lexical URL canonicalization. No DNS or network operations."""
import ipaddress
import re
from urllib.parse import urlsplit, urlunsplit

MAX_URL_LENGTH = 65_536
NORMALIZATION_RULES = [
    "Trim leading/trailing whitespace; reject remaining whitespace, control characters, and isolated Unicode surrogates.",
    "Accept HTTP/HTTPS only. Add https:// to a schemeless hostname; https: to //host.",
    "Lowercase scheme and hostname; strip one trailing hostname dot; encode Unicode host using Python IDNA (IDNA2003).",
    "IPv4 is normalized using ipaddress; IPv6 is compressed and enclosed in brackets.",
    "Preserve userinfo, path, query, case, percent-escape spelling, and explicit ports; strip fragment.",
    "Canonicalize an empty query marker away; do not collapse paths or remove explicit default ports.",
    "Reject missing hosts, invalid labels/ports, malformed percent escapes, backslashes, and URLs over 65536 Unicode code points.",
    "Do not resolve hosts, fetch pages, or follow redirects.",
]


def normalize_url(value: str) -> str:
    if not isinstance(value, str):
        raise ValueError("URL must be a string")
    value = value.strip()
    if not value or len(value) > MAX_URL_LENGTH:
        raise ValueError("Empty URL or URL exceeds 65536 code points")
    if any(c.isspace() or ord(c) < 32 or ord(c) == 127 or 0xD800 <= ord(c) <= 0xDFFF for c in value) or "\\" in value:
        raise ValueError("Whitespace, controls, and backslashes are invalid")
    if re.search(r"%(?![0-9a-fA-F]{2})", value):
        raise ValueError("Malformed percent escape")
    if value.startswith("//"):
        value = "https:" + value
    elif "://" not in value:
        # A dotted host:port or bracketed IPv6 is not an unsupported scheme.
        prefix = value.split("/", 1)[0].split("?", 1)[0].split("#", 1)[0]
        if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", value) and not (
            re.match(r"^[^/@:\[\]]+:\d+$", prefix) or prefix.startswith("[")
        ):
            raise ValueError("Only HTTP and HTTPS URLs are accepted")
        value = "https://" + value
    try:
        parsed = urlsplit(value)
        if parsed.scheme.lower() not in {"http", "https"} or not parsed.netloc or not parsed.hostname:
            raise ValueError("HTTP(S) URL with a hostname is required")
        hostname = parsed.hostname[:-1] if parsed.hostname.endswith(".") else parsed.hostname
        if "%" in hostname:
            raise ValueError("Scoped or percent-encoded hostname is unsupported")
        try:
            address = ipaddress.ip_address(hostname)
            hostname = address.compressed
            if address.version == 6:
                hostname = f"[{hostname}]"
        except ValueError:
            hostname = hostname.encode("idna").decode("ascii").lower()
            labels = hostname.split(".")
            if len(hostname) > 253 or any(
                not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", label)
                for label in labels
            ):
                raise ValueError("Invalid hostname")
            if re.fullmatch(r"[0-9.]+", hostname):
                raise ValueError("Malformed IPv4 hostname")
        port = parsed.port  # Access validates the numeric port and 0..65535 range.
        if parsed.netloc.endswith(":") or port == 0:
            raise ValueError("Invalid port")
        userinfo = parsed.netloc.rsplit("@", 1)[0] + "@" if "@" in parsed.netloc else ""
        if parsed.netloc.count("@") > 1:
            raise ValueError("Unescaped @ in userinfo")
        authority = userinfo + hostname + (f":{port}" if port is not None else "")
        canonical = urlunsplit((parsed.scheme.lower(), authority, parsed.path, parsed.query, ""))
        if len(canonical) > MAX_URL_LENGTH:
            raise ValueError("Canonical URL exceeds 65536 code points")
        return canonical
    except (UnicodeError, ValueError) as exc:
        raise ValueError(f"Invalid URL: {exc}") from exc


def try_normalize_url(value: str) -> str | None:
    """Use this at an inference boundary: malformed inputs return None, not a score."""
    try:
        return normalize_url(value)
    except ValueError:
        return None

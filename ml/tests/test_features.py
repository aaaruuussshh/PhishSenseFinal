"""Synthetic URL strings here are unit fixtures, never training data."""
import json
import math
import unittest
from pathlib import Path
from unittest.mock import patch

from ml.src.features import FEATURE_COUNT, FEATURE_NAMES, extract_features, feature_schema
from ml.src.onnx_export import PARITY_URLS
from ml.src.url_normalizer import MAX_URL_LENGTH, normalize_url, try_normalize_url


class NormalizerTests(unittest.TestCase):
    def test_preserves_path_query_and_percent_escapes(self):
        self.assertEqual(normalize_url("  HTTPS://EXAMPLE.COM/Case/%2f?X=A%20B#fragment  "),
                         "https://example.com/Case/%2f?X=A%20B")

    def test_schemeless(self):
        for raw, expected in (("example.com/a", "https://example.com/a"),
                              ("//EXAMPLE.COM/a", "https://example.com/a"),
                              ("localhost:8000/a", "https://localhost:8000/a")):
            self.assertEqual(normalize_url(raw), expected)

    def test_unicode_hostname_idna(self):
        url = "https://BÜCHER.example/straße?q=café"
        self.assertEqual(normalize_url(url), "https://xn--bcher-kva.example/straße?q=café")
        self.assertEqual(normalize_url(url), normalize_url(url))

    def test_ip_and_explicit_default_port(self):
        self.assertEqual(normalize_url("http://192.168.1.1:80/a"), "http://192.168.1.1:80/a")
        self.assertEqual(normalize_url("https://[2001:0db8::1]:443/"), "https://[2001:db8::1]:443/")

    def test_trailing_dot_empty_query_userinfo(self):
        self.assertEqual(normalize_url("https://USER:Pass@EXAMPLE.COM./?"), "https://USER:Pass@example.com/")

    def test_rejects_invalid_without_crash(self):
        for url in (None, "", "  ", "ftp://example.com", "javascript:alert(1)", "mailto:a@example.com",
                    "https:///missing", "https://bad host/", "https://example.com/%GG", "https://example.com/%",
                    "https://example.com:99999/", "https://example.com:/", "http://example.com:0/",
                    "https://-bad.com", "https://bad_.com", "https://example..com", "https://example.com../",
                    "https://256.1.1.1/", "https://example.com\\evil", "https://[broken]/",
                    "https://[fe80::1%25eth0]/", "https://a@b@example.com", "https://example.com/\ud800"):
            with self.subTest(url=url):
                self.assertIsNone(try_normalize_url(url))

    def test_extremely_long_url_bounded(self):
        self.assertIsNone(try_normalize_url("https://example.com/" + "a" * (MAX_URL_LENGTH + 1)))
        accepted = "https://example.com/" + "a" * 20_000
        self.assertEqual(normalize_url(accepted), accepted)

    def test_idempotence(self):
        for url in PARITY_URLS:
            self.assertEqual(normalize_url(normalize_url(url)), normalize_url(url))


class FeatureTests(unittest.TestCase):
    def values(self, url):
        return dict(zip(FEATURE_NAMES, extract_features(url)))

    def test_fixed_length_and_order(self):
        self.assertEqual(FEATURE_COUNT, 38)
        self.assertEqual(len(set(FEATURE_NAMES)), 38)
        expected = ("url_length hostname_length path_length query_length dot_count hyphen_count underscore_count slash_count "
                    "digit_count at_count question_count equals_count ampersand_count percent_count colon_count digit_ratio "
                    "special_char_ratio hostname_dot_count hostname_hyphen_count hostname_digit_count subdomain_depth path_depth "
                    "query_parameter_count url_entropy hostname_entropy max_token_length average_token_length has_ip_hostname "
                    "has_punycode uses_http_not_https has_explicit_port suspicious_token_count suspicious_token_ratio "
                    "repeated_character_run_max encoded_character_count hostname_to_url_length_ratio path_to_url_length_ratio "
                    "query_to_url_length_ratio").split()
        self.assertEqual(FEATURE_NAMES, tuple(expected))
        for url in PARITY_URLS:
            with self.subTest(url=url[:80]):
                features = extract_features(url)
                self.assertEqual(len(features), 38)
                self.assertEqual(features, extract_features(url))
                self.assertTrue(all(math.isfinite(value) for value in features))

    def test_simple_obvious_values(self):
        values = self.values("https://example.com")
        self.assertEqual(values["url_length"], 19)
        self.assertEqual(values["hostname_length"], 11)
        self.assertEqual(values["path_length"], 0)
        self.assertEqual(values["slash_count"], 2)
        self.assertEqual(values["colon_count"], 1)
        self.assertEqual(values["dot_count"], 1)
        self.assertEqual(values["suspicious_token_count"], 0)
        self.assertEqual(values["uses_http_not_https"], 0)
        self.assertAlmostEqual(values["hostname_to_url_length_ratio"], 11/19)

    def test_http_login(self):
        values = self.values("http://example.com/login")
        self.assertEqual(values["uses_http_not_https"], 1)
        self.assertEqual(values["suspicious_token_count"], 1)
        self.assertEqual(values["path_depth"], 1)
        self.assertEqual(values["path_length"], 6)

    def test_suspicious_keywords_query_digits(self):
        values = self.values("https://secure-login.example.com/account/verify?id=123")
        self.assertEqual(values["suspicious_token_count"], 4)
        self.assertEqual(values["query_parameter_count"], 1)
        self.assertEqual(values["digit_count"], 3)
        self.assertEqual(values["path_depth"], 2)
        self.assertEqual(values["hostname_hyphen_count"], 1)
        self.assertEqual(values["subdomain_depth"], 1)

    def test_ip_punycode_ports(self):
        self.assertEqual(self.values("https://192.168.1.1/login")["has_ip_hostname"], 1)
        self.assertEqual(self.values("https://192.168.1.1/login")["subdomain_depth"], 0)
        self.assertEqual(self.values("https://[2001:db8::1]/")["has_ip_hostname"], 1)
        self.assertEqual(self.values("https://xn--example-9za.com/")["has_punycode"], 1)
        self.assertEqual(self.values("https://example.com:443/")["has_explicit_port"], 1)

    def test_encoding_is_not_decoded(self):
        values = self.values("https://example.com/%6Cogin/%20?x=%26")
        self.assertEqual(values["encoded_character_count"], 3)
        self.assertEqual(values["percent_count"], 3)
        self.assertEqual(values["suspicious_token_count"], 0)
        self.assertEqual(values["query_parameter_count"], 1)

    def test_empty_duplicate_query_many_subdomains(self):
        self.assertEqual(self.values("https://example.com/?")["query_length"], 0)
        self.assertEqual(self.values("https://a.b.c.d.example.com/?a=1&&a=2&")["query_parameter_count"], 2)
        self.assertEqual(self.values("https://a.b.c.d.example.com/")["subdomain_depth"], 4)

    def test_repetitions_tokens_and_unicode_length(self):
        values = self.values("https://example.com/aaaaaaaa/LOGIN/login/notlogin?gift=gift")
        self.assertEqual(values["repeated_character_run_max"], 8)
        self.assertEqual(values["suspicious_token_count"], 4)
        self.assertEqual(self.values("https://example.com/😀")["path_length"], 2)

    def test_long_url_is_finite(self):
        self.assertTrue(all(math.isfinite(value) for value in extract_features("https://example.com/" + "x" * 20_000)))

    def test_no_network_calls(self):
        with patch("socket.getaddrinfo", side_effect=AssertionError("DNS forbidden")), \
             patch("socket.create_connection", side_effect=AssertionError("Network forbidden")):
            for url in PARITY_URLS:
                extract_features(url)

    def test_saved_schema_and_golden_contract(self):
        artifacts = Path(__file__).resolve().parents[1] / "artifacts"
        self.assertEqual(json.loads((artifacts / "feature_schema.json").read_text(encoding="utf-8")), feature_schema())
        vectors = json.loads((artifacts / "feature_test_vectors.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(vectors["vectors"]), 20)
        for entry in vectors["vectors"]:
            self.assertEqual(entry["features"], extract_features(entry["url"]))

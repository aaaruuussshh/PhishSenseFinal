import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch

from ml.src.features_v2 import FEATURE_COUNT, FEATURE_NAMES, extract_features
from ml.src.url_normalizer_v2 import normalize_url


class V2ContractTests(unittest.TestCase):
    def equivalent(self, urls):
        self.assertEqual(len({normalize_url(url) for url in urls}), 1)
        self.assertEqual(len({tuple(extract_features(url)) for url in urls}), 1)

    def test_root_trailing_slash_invariance(self):
        self.equivalent(['https://example.com', 'https://example.com/'])
        self.equivalent(['http://example.com', 'http://example.com/'])
        self.equivalent(['https://example.com?x=1', 'https://example.com/?x=1'])

    def test_host_case_invariance(self):
        self.equivalent(['https://EXAMPLE.com', 'https://example.com/'])

    def test_fragment_invariance(self):
        self.equivalent(['https://example.com/#fragment', 'https://example.com/'])

    def test_default_port_invariance(self):
        self.equivalent(['https://example.com:443/', 'https://example.com'])
        self.equivalent(['http://example.com:80/', 'http://example.com'])
        self.equivalent(['https://[2001:db8::1]:443/', 'https://[2001:db8::1]'])

    def test_meaningful_path_and_scheme_distinct(self):
        for other in ['https://example.com/login', 'http://example.com/', 'https://example.com:8443/']:
            self.assertNotEqual(normalize_url(other), normalize_url('https://example.com/'))
            self.assertNotEqual(extract_features(other), extract_features('https://example.com/'))

    def test_path_slash_not_scheme(self):
        self.assertEqual(FEATURE_COUNT, 37)
        self.assertNotIn('slash_count', FEATURE_NAMES)
        self.assertNotIn('colon_count', FEATURE_NAMES)
        index = FEATURE_NAMES.index('path_slash_count')
        self.assertEqual(extract_features('https://example.com/')[index], 0)
        self.assertEqual(extract_features('https://example.com/a/b?q=/x')[index], 2)

    def test_percent_encoding_query_userinfo_unicode(self):
        url = normalize_url('https://user:pass@BÜCHER.example:443/%2fA?x=%26&x=2#removed')
        self.assertEqual(url, 'https://user:pass@xn--bcher-kva.example/%2fA?x=%26&x=2')
        self.assertNotEqual(normalize_url('https://example.com/%2F'), normalize_url('https://example.com/'))

    def test_invalid_and_idempotent_offline(self):
        with patch('socket.getaddrinfo', side_effect=AssertionError('No DNS')):
            for url in ['example.com/', 'https://example.com:443/#a', 'https://example.com/login?a=1']:
                self.assertEqual(normalize_url(normalize_url(url)), normalize_url(url))
            for url in ['ftp://example.com', 'https://bad host/', 'https://example.com/%zz']:
                with self.assertRaises(ValueError):
                    normalize_url(url)

    def test_original_mapping_canonicalization_before_dedup_and_conflict(self):
        from ml.src.pipeline_v2 import load_v2_dataset
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'real_format_fixture.csv'
            path.write_text('URL,label,URLLength\nhttps://bad.test,0,999\nhttps://bad.test:443/,0,999\nhttps://good.test,1,999\nhttps://conflict.test,0,999\nhttps://conflict.test/,1,999\n', encoding='utf-8')
            rows, census = load_v2_dataset(path)
            self.assertEqual({r.url: r.label for r in rows}, {'https://bad.test': 1, 'https://good.test': 0})
            self.assertEqual(census['raw_rows'], 5)
            self.assertEqual(census['duplicates_removed'], 1)
            self.assertEqual(census['conflicting_rows_removed'], 2)


if __name__ == '__main__':
    unittest.main()

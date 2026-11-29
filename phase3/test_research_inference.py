"""Unlabelled fixture checks only; never opens TRAIN/VALIDATION/TEST row files."""
import unittest
from unittest.mock import patch
from phase3 import research_inference as lab
from ml.src.features_v3 import extract_features


class FrozenResearchInferenceTests(unittest.TestCase):
    def test_original_feature_values_and_path_query_are_preserved(self):
        result = lab.compare_url('HTTPS://Example.COM:443/docs/view?file=A%2Fb#section')
        self.assertEqual(result['canonicalUrl'], 'https://example.com/docs/view?file=A%2Fb')
        full = extract_features(result['canonicalUrl'])
        import numpy as np
        indices = [0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,20,21,22,23,24,25,28,30,31,32,33,34,35,36]
        self.assertEqual([f['value'] for f in result['features']], np.asarray(full, dtype=np.float32)[indices].astype(float).tolist())
        self.assertEqual(result['featureCount'], 30)
        self.assertTrue(result['researchOnly'])
        self.assertFalse(result['controlsProtection'])
        self.assertEqual(result['validationStatus'], 'FROZEN_FAILED_EXTERNAL')

    def test_frozen_root_equivalence_still_holds(self):
        a, b = lab.compare_url('https://example.com'), lab.compare_url('https://example.com/')
        self.assertEqual(a['modelOutput'], b['modelOutput'])
        self.assertEqual(a['features'], b['features'])

    def test_artifact_mismatch_is_rejected_before_deserialization(self):
        with patch.object(lab, 'MODEL_SHA', '0' * 64), patch('joblib.load') as load:
            with self.assertRaises(RuntimeError):
                lab.compare_url('https://example.com')
        load.assert_not_called()

    def test_invalid_urls_are_not_scored(self):
        for url in ('', 'ftp://example.com', 'https://exa mple.com', 'https://example.com/%zz'):
            with self.subTest(url=url), self.assertRaises(ValueError):
                lab.compare_url(url)

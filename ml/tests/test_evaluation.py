"""Artificial label/probability arrays test arithmetic only; no benchmark or training."""
import unittest

import numpy as np

from ml.src.evaluation import choose_model, metrics, select_thresholds, selection_uncertainty, wilson_lower
from ml.src.onnx_export import calibrated_probability


class EvaluationTests(unittest.TestCase):
    def test_metrics_known_confusion(self):
        result = metrics([0, 0, 1, 1], [.1, .8, .2, .9])
        self.assertEqual(result["confusion_matrix"], [[1, 1], [1, 1]])
        for field in ("precision", "recall", "f1", "false_positive_rate", "false_negative_rate"):
            self.assertEqual(result[field], .5)
        self.assertAlmostEqual(result["brier_score"], (.01 + .64 + .64 + .01)/4)

    def test_invalid_probabilities_labels_thresholds(self):
        for y, p in (([0, 1], [0, float("nan")]), ([0, 1], [0, float("inf")]),
                     ([0, 1], [0, 1.1]), ([0, 1], [-.1, .9]), ([0, 1], [.5]),
                     ([0, 0], [.2, .3]), ([.5, 1], [.5, .6])):
            with self.assertRaises(ValueError):
                metrics(y, p)
        for threshold in (-1, 2, float("nan")):
            with self.assertRaises(ValueError):
                metrics([0, 1], [.1, .9], threshold)

    def test_too_small_validation_does_not_force_thresholds(self):
        result = select_thresholds([0] * 10 + [1] * 10, [.1] * 10 + [.9] * 10)
        self.assertFalse(result["targets_supported"])
        self.assertIsNone(result["threshold_medium"])
        self.assertIsNone(result["threshold_high"])
        self.assertIsNotNone(result["empirical_medium_operating_point"])

    def test_supported_thresholds_ordered(self):
        y = [0] * 200 + [1] * 200
        probabilities = np.r_[np.linspace(.01, .65, 200), np.linspace(.70, .99, 200)]
        result = select_thresholds(y, probabilities)
        self.assertTrue(result["targets_supported"])
        self.assertLess(result["threshold_medium"], result["threshold_high"])
        self.assertGreaterEqual(result["medium_operating_point"]["recall_wilson_lower_95"], .95)
        self.assertGreaterEqual(result["high_operating_point"]["precision_wilson_lower_95"], .90)

    def test_unseparable_ties_no_forced_order(self):
        result = select_thresholds([0] * 100 + [1] * 100, [.5] * 200)
        self.assertFalse(result["targets_supported"])

    def test_wilson_bounds(self):
        self.assertEqual(wilson_lower(0, 0), 0)
        self.assertLess(wilson_lower(10, 10), .95)
        self.assertGreater(wilson_lower(200, 200), .95)

    @staticmethod
    def candidate(name, auc, compatible=True):
        return {"name": name, "onnx_compatible": compatible, "onnx_size_bytes": 100,
                "inference_latency_ms_per_url": 1,
                "validation_metrics": {"pr_auc": auc, "recall": .9, "false_positive_rate": .1, "brier_score": .1}}

    def test_simpler_within_one_point(self):
        candidates = [self.candidate("logistic_regression", .795), self.candidate("random_forest", .80),
                      self.candidate("hist_gradient_boosting", .81, False)]
        self.assertEqual(choose_model(candidates)["name"], "logistic_regression")

    def test_larger_gain_selects_better_compatible(self):
        candidates = [self.candidate("logistic_regression", .7), self.candidate("random_forest", .8)]
        self.assertEqual(choose_model(candidates)["name"], "random_forest")
        with self.assertRaises(ValueError):
            choose_model([self.candidate("logistic_regression", .99, False)])

    def test_sigmoid_stable_and_monotonic(self):
        output = calibrated_probability([0., .1, .5, .9, 1.], {"slope": 2., "intercept": .2})
        self.assertTrue(np.isfinite(output).all())
        self.assertTrue(np.all(np.diff(output) > 0))
        self.assertTrue(np.all((output >= 0) & (output <= 1)))
        np.testing.assert_allclose(calibrated_probability([.1, .9]), [.1, .9])

    def test_paired_domain_bootstrap_does_not_claim_winner(self):
        y, p = [0, 1] * 10, [.1, .9] * 10
        domains = [f"domain{i}" for i in range(10) for _ in range(2)]
        result = selection_uncertainty(y, p, p, domains)
        self.assertEqual(result["selected_minus_best_pr_auc_interval_95"], [0, 0])
        self.assertFalse(result["difference_distinguishable_from_zero"])
        self.assertFalse(result["superiority_claimed"])

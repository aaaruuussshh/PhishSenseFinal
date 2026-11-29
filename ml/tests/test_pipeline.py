"""Pipeline guards and ONNX graph plumbing use untrained mathematical stubs only."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import numpy as np
from onnx import TensorProto, helper, numpy_helper

from ml.src.features import FEATURE_COUNT
from ml.src.inference import UrlClassifier
from ml.src.onnx_export import convert_model, verify_parity
from ml.src.pipeline import candidates, run_pipeline


class MathematicalStub:
    """Not a learned estimator. Coefficients are just unit-test graph fixtures."""
    named_steps = {"classifier": object()}

    def predict_proba(self, x):
        probability = 1 / (1 + np.exp(-(.005 * x[:, 0].astype(np.float64) - .1)))
        return np.c_[1 - probability, probability]


def stub_graph(*args, **kwargs):
    weights = np.zeros((FEATURE_COUNT, 1), dtype=np.float32)
    weights[0, 0] = .005
    graph = helper.make_graph([
        helper.make_node("Gemm", ["features", "weights", "bias"], ["logit"]),
        helper.make_node("Sigmoid", ["logit"], ["positive"]),
        helper.make_node("Sub", ["one", "positive"], ["negative"]),
        helper.make_node("Concat", ["negative", "positive"], ["probabilities"], axis=1),
    ], "unit_fixture_only", [helper.make_tensor_value_info("features", TensorProto.FLOAT, [None, FEATURE_COUNT])],
       [helper.make_tensor_value_info("positive", TensorProto.FLOAT, [None, 1]),
        helper.make_tensor_value_info("probabilities", TensorProto.FLOAT, [None, 2])],
       [numpy_helper.from_array(weights, "weights"), numpy_helper.from_array(np.array([-.1], dtype=np.float32), "bias"),
        numpy_helper.from_array(np.array(1., dtype=np.float32), "one")])
    model = helper.make_model(graph, opset_imports=[helper.make_opsetid("", 17)])
    model.ir_version = 10
    return model


class PipelineTests(unittest.TestCase):
    def test_no_dataset_stops_before_training(self):
        with tempfile.TemporaryDirectory() as folder, patch("ml.src.pipeline.candidates") as factory:
            root = Path(folder)
            result = run_pipeline([], root=root)
            factory.assert_not_called()
            self.assertEqual(result["status"], "DATA_REQUIRED")
            self.assertEqual(result["models_trained"], [])
            self.assertFalse(result["dataset_available"])
            self.assertTrue((root / "artifacts" / "feature_schema.json").is_file())
            self.assertFalse((root / "artifacts" / "phishsense_url_v1.onnx").exists())
            self.assertFalse((root / "artifacts" / "model_metadata.json").exists())
            self.assertFalse((root / "reports" / "final_test_metrics.json").exists())
            self.assertFalse((root / "reports" / "model_comparison.csv").exists())
            census = json.loads((root / "reports" / "data_census.json").read_text())
            self.assertEqual(census["raw_rows"], 0)
            report = (root / "reports" / "URL_ML_V1_REPORT.md").read_text(encoding="utf-8")
            self.assertIn("Domain overlap is unmeasured, not zero", report)

    def test_test_lock_prevents_reevaluation(self):
        with tempfile.TemporaryDirectory() as folder, patch("ml.src.pipeline.candidates") as factory:
            root = Path(folder)
            (root / "reports").mkdir()
            (root / "reports" / "test_lock.json").write_text("{}")
            with self.assertRaisesRegex(ValueError, "already locked"):
                run_pipeline([], root=root)
            factory.assert_not_called()

    def test_only_requested_candidates_and_train_fitted_scaler(self):
        from skl2onnx._supported_operators import sklearn_operator_name_map
        models = candidates()
        self.assertEqual(set(models), {"logistic_regression", "random_forest", "hist_gradient_boosting"})
        self.assertIn("scaler", models["logistic_regression"].named_steps)
        self.assertFalse(hasattr(models["logistic_regression"].named_steps["scaler"], "mean_"))
        for model in models.values():
            self.assertFalse(hasattr(model.named_steps["classifier"], "classes_"))
            self.assertIn(type(model.named_steps["classifier"]), sklearn_operator_name_map)

    def test_onnx_probability_graph_plumbing_without_training(self):
        for calibration in (None, {"slope": 1.5, "intercept": -.2}):
            with self.subTest(calibration=calibration), patch("ml.src.onnx_export.convert_sklearn", side_effect=stub_graph):
                model = MathematicalStub()
                graph = convert_model(model, calibration)
                parity = verify_parity(model, graph, calibration)
                self.assertGreaterEqual(parity["url_count"], 20)
                self.assertLessEqual(parity["maximum_probability_delta"], 1e-5)
                # No stub graph is saved as a PhishSense model artifact.

    def test_parity_minimum_url_count(self):
        with self.assertRaisesRegex(ValueError, "20"):
            verify_parity(MathematicalStub(), None, urls=["https://example.com"])

    def test_invalid_inference_has_no_probability(self):
        classifier = UrlClassifier.__new__(UrlClassifier)
        classifier.session = Mock()
        self.assertIsNone(classifier.predict("not a url"))
        self.assertIsNone(classifier.predict("https://example.com/" + "x" * 70_000))
        classifier.session.run.assert_not_called()

    def test_reference_inference_no_network(self):
        classifier = UrlClassifier.__new__(UrlClassifier)
        classifier.session = Mock()
        classifier.session.run.return_value = [np.array([.33], dtype=np.float32)]
        with patch("socket.getaddrinfo", side_effect=AssertionError("DNS forbidden")), \
             patch("socket.create_connection", side_effect=AssertionError("Network forbidden")):
            self.assertAlmostEqual(classifier.predict("https://example.com"), .33, places=6)
        supplied = classifier.session.run.call_args.args[1]["features"]
        self.assertEqual(supplied.shape, (1, 38))
        self.assertEqual(supplied.dtype, np.float32)

"""Export one float probability per URL feature row, including optional sigmoid calibration."""
import numpy as np
import onnx
import onnxruntime as ort
from onnx import TensorProto, helper, numpy_helper
from skl2onnx import convert_sklearn
from skl2onnx.common.data_types import FloatTensorType

from .features import FEATURE_COUNT, extract_features

PARITY_URLS = (
    "https://example.com", "http://example.com/login", "https://secure-login.example.com/account/verify?id=123",
    "https://192.168.1.1/login", "https://xn--example-9za.com/", "https://example.org/a?x=1&y=2",
    "https://example.org/%2F%20?x=%26", "https://a.b.c.d.example.org/", "https://example.org/aaaaaa",
    "http://example.org:8080/auth", "https://user:pass@example.org/a", "https://[2001:db8::1]/login",
    "https://bücher.example/straße?q=café", "example.org/payment", "https://example.org/?",
    "https://example.org/?x=1&&x=2&", "https://example.org/UPPER/Case", "https://example.org/path#ignored",
    "https://example.org/" + "x" * 4096, "https://example.org/security/bonus/gift/prize",
    "https://host-12345.example.org/verify", "https://example.org/a_b", "https://example.org:443/",
    "https://example.org/😀?q=😀",
)


def calibrated_probability(raw, calibration=None):
    raw = np.asarray(raw, dtype=np.float64)
    if calibration is None:
        return raw
    clipped = np.clip(raw, 1e-7, 1 - 1e-7)
    z = calibration["slope"] * np.log(clipped / (1 - clipped)) + calibration["intercept"]
    # Stable sigmoid without exp overflow.
    return np.exp(-np.logaddexp(0, -z))


def convert_model(model, calibration=None):
    classifier = model.named_steps["classifier"]
    graph = convert_sklearn(model, initial_types=[("features", FloatTensorType([None, FEATURE_COUNT]))],
                            options={id(classifier): {"zipmap": False}}, target_opset=17)
    probability_name = graph.graph.output[1].name
    graph.graph.initializer.extend([
        numpy_helper.from_array(np.array([1], dtype=np.int64), "ps_class_index"),
        numpy_helper.from_array(np.array([1], dtype=np.int64), "ps_squeeze_axis"),
    ])
    graph.graph.node.append(helper.make_node("Gather", [probability_name, "ps_class_index"], ["ps_positive_column"], axis=1))
    graph.graph.node.append(helper.make_node("Squeeze", ["ps_positive_column", "ps_squeeze_axis"], ["ps_raw_probability"]))
    output_source = "ps_raw_probability"
    if calibration is not None:
        constants = {"ps_min": 1e-7, "ps_max": 1 - 1e-7, "ps_one": 1.,
                     "ps_slope": calibration["slope"], "ps_intercept": calibration["intercept"]}
        graph.graph.initializer.extend(numpy_helper.from_array(np.array(value, dtype=np.float32), key)
                                      for key, value in constants.items())
        graph.graph.node.extend([
            helper.make_node("Clip", [output_source, "ps_min", "ps_max"], ["ps_clipped"]),
            helper.make_node("Sub", ["ps_one", "ps_clipped"], ["ps_complement"]),
            helper.make_node("Div", ["ps_clipped", "ps_complement"], ["ps_odds"]),
            helper.make_node("Log", ["ps_odds"], ["ps_logit"]),
            helper.make_node("Mul", ["ps_logit", "ps_slope"], ["ps_scaled"]),
            helper.make_node("Add", ["ps_scaled", "ps_intercept"], ["ps_calibrated_logit"]),
            helper.make_node("Sigmoid", ["ps_calibrated_logit"], ["ps_calibrated_probability"]),
        ])
        output_source = "ps_calibrated_probability"
    graph.graph.node.append(helper.make_node("Identity", [output_source], ["phishing_probability"]))
    del graph.graph.output[:]
    graph.graph.output.append(helper.make_tensor_value_info("phishing_probability", TensorProto.FLOAT, [None]))
    onnx.checker.check_model(graph)
    return graph


def verify_parity(model, graph, calibration=None, urls=PARITY_URLS):
    if len(urls) < 20:
        raise ValueError("Parity requires at least 20 deterministic URLs")
    features = np.asarray([extract_features(url) for url in urls], dtype=np.float32)
    python_p = calibrated_probability(model.predict_proba(features)[:, 1], calibration)
    session = ort.InferenceSession(graph.SerializeToString(), providers=["CPUExecutionProvider"])
    onnx_p = session.run(["phishing_probability"], {"features": features})[0]
    if onnx_p.shape != python_p.shape or not np.all(np.isfinite(onnx_p)) or np.any((onnx_p < 0) | (onnx_p > 1)):
        raise ValueError("ONNX probability output contract failed")
    delta = float(np.max(np.abs(python_p - onnx_p)))
    if delta > 1e-5:
        raise ValueError(f"ONNX probability delta {delta:.8g} exceeds 1e-5")
    return {"url_count": len(urls), "maximum_probability_delta": delta, "tolerance": 1e-5,
            "input_name": "features", "output_name": "phishing_probability", "provider": "CPUExecutionProvider"}

"""Offline ONNX reference inference. Model deployment is deliberately not wired to Android."""
import hashlib
import json
from pathlib import Path

import numpy as np
import onnxruntime as ort

from .features import FEATURE_COUNT, SCHEMA_VERSION, extract_features, feature_schema
from .url_normalizer import try_normalize_url


class UrlClassifier:
    def __init__(self, artifacts: Path):
        artifacts = Path(artifacts)
        schema_path = artifacts / "feature_schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        self.metadata = json.loads((artifacts / "model_metadata.json").read_text(encoding="utf-8"))
        digest = hashlib.sha256(schema_path.read_bytes()).hexdigest()
        if schema != feature_schema() or self.metadata.get("feature_count") != FEATURE_COUNT or self.metadata.get("schema_version") != SCHEMA_VERSION or self.metadata.get("feature_schema_sha256") != digest:
            raise ValueError("Feature schema does not match the model contract")
        self.session = ort.InferenceSession(str(artifacts / "phishsense_url_v1.onnx"), providers=["CPUExecutionProvider"])
        props = self.session.get_modelmeta().custom_metadata_map
        if props.get("feature_schema_sha256") != digest or props.get("schema_version") != SCHEMA_VERSION:
            raise ValueError("ONNX model/schema identity mismatch")

    def predict(self, url: str) -> float | None:
        canonical = try_normalize_url(url)
        if canonical is None:
            return None
        features = np.asarray([extract_features(canonical)], dtype=np.float32)
        probability = float(self.session.run(["phishing_probability"], {"features": features})[0][0])
        if not np.isfinite(probability) or not 0 <= probability <= 1:
            raise ValueError("Invalid model probability")
        return probability

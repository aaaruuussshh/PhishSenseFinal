"""Replay the saved research model on its decision groups without opening a sealed test."""

import argparse
import importlib.util
import json
from pathlib import Path

import joblib
import numpy as np

from train import ARTIFACTS, REPORTS, Evaluation, checksum, load_data, load_protocol, predict_bundle, save_json


def score_rules(helper_path, urls):
    spec = importlib.util.spec_from_file_location("phishsense_prior_rule_audit", helper_path)
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    result = helper.compiled_score(urls)
    return {
        "rule_score": np.array([band in ("MEDIUM", "HIGH") for band, _, _ in result], dtype=float),
        "with_message_context": np.array(
            [band in ("MEDIUM", "HIGH") or context == "true" for band, _, context in result],
            dtype=float,
        ),
        "unparsed": sum(band == "UNPARSED" for band, _, _ in result),
        "unchanged_by_extractor": sum(exact == "true" for _, exact, _ in result),
    }


def verify(name, helper_path):
    report = json.loads((REPORTS / f"{name}.json").read_text(encoding="utf-8"))
    protocol, census, path = load_protocol(report.get("revision", "initial"))
    model_path = ARTIFACTS / f"{name}.joblib"
    if checksum(model_path) != report["selected_artifact_sha256"]:
        raise ValueError("Saved artifact does not match the reported checksum")
    bundle = joblib.load(model_path)
    if bundle["deployment_approved"] or bundle["corpus_sha256"] != census["corpus_sha256"]:
        raise ValueError("The research label or corpus hash is invalid")
    data = load_data(path)
    indices = data.roles["decision"]
    urls = [data.urls[index] for index in indices]
    evaluator = Evaluation(data, indices, protocol["goal"])
    probabilities = predict_bundle(bundle, urls)
    if not np.all(np.isfinite(probabilities)) or np.any((probabilities < 0) | (probabilities > 1)):
        raise ValueError("The artifact returned invalid probabilities")
    result = evaluator.evaluate(probabilities, bundle["threshold"])
    expected = report["candidates"][report["selected"]]["decision"]
    for key in ("tp", "fp", "tn", "fn"):
        if result["overall"][key] != expected["overall"][key]:
            raise ValueError(f"The reloaded artifact changed decision count {key}")
    print("Reloaded artifact reproduced all four confusion-matrix counts.", flush=True)
    if helper_path:
        rules = score_rules(helper_path, urls)
        baselines = {
            "comparison_input": "Same scheme-neutral decision URLs, one per neutral reference message",
            "unparsed": rules["unparsed"],
            "unchanged_by_extractor": rules["unchanged_by_extractor"],
            "url_rules": evaluator.evaluate(rules["rule_score"], 0.5),
            "with_message_context": evaluator.evaluate(rules["with_message_context"], 0.5),
        }
        save_json(REPORTS / f"{name}_app_rule_baseline.json", baselines)
        print(f"Compiled app URL rules scored {len(urls):,} matching decision URLs.", flush=True)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name", default="v5_expanded")
    parser.add_argument("--android-helper", type=Path, help="Optional path to the already built app rules audit helper.")
    arguments = parser.parse_args()
    verify(arguments.name, arguments.android_helper)

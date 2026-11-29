"""Run from the repository root: python -m ml.src.pipeline [--input real.csv]."""
import argparse
import csv
import hashlib
import json
import pickle
import platform
import statistics
import time
from pathlib import Path

import joblib
import numpy as np
import onnx
import onnxruntime as ort
import sklearn
import tldextract
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from .dataset import SEED, grouped_partition, load_dataset, split_dataset, write_processed
from .evaluation import choose_model, metrics, select_thresholds, selection_uncertainty
from .features import FEATURE_COUNT, SCHEMA_VERSION, extract_features, feature_schema
from .onnx_export import PARITY_URLS, calibrated_probability, convert_model, verify_parity

MODEL_VERSION = "phishsense-url-v1"
ML_ROOT = Path(__file__).resolve().parents[1]


def write_json(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")


def _arrays(rows):
    return np.asarray([extract_features(row.url) for row in rows], dtype=np.float32), np.asarray([row.label for row in rows], dtype=np.int64)


def candidates():
    return {
        "logistic_regression": Pipeline([("scaler", StandardScaler()),
                                         ("classifier", LogisticRegression(max_iter=2000, random_state=SEED))]),
        "random_forest": Pipeline([("classifier", RandomForestClassifier(n_estimators=200, max_depth=20,
                                         min_samples_leaf=2, random_state=SEED, n_jobs=-1))]),
        "hist_gradient_boosting": Pipeline([("classifier", HistGradientBoostingClassifier(max_iter=200,
                                         max_leaf_nodes=31, l2_regularization=1., early_stopping=False, random_state=SEED))]),
    }


def _latency(model, rows, calibration=None):
    # Warm first; include normalization and feature extraction, with single-row CPU inference.
    sample = rows[:min(len(rows), 256)]
    for row in sample[:5]:
        model.predict_proba(np.asarray([extract_features(row.url)], dtype=np.float32))
    times = []
    for _ in range(3):
        for row in sample:
            start = time.perf_counter()
            raw = model.predict_proba(np.asarray([extract_features(row.url)], dtype=np.float32))[:, 1]
            calibrated_probability(raw, calibration)
            times.append((time.perf_counter() - start) * 1000)
    return {"mean_ms_per_url": statistics.mean(times), "median_ms_per_url": statistics.median(times), "p95_ms_per_url": float(np.percentile(times, 95)),
            "sample_count": len(sample), "repetitions": 3, "includes_feature_extraction": True,
            "scope": "This Python CPU host; not Android or OPPO latency"}


def _calibrate(model, fit_rows, decision_rows):
    fit_x, fit_y = _arrays(fit_rows)
    decision_x, decision_y = _arrays(decision_rows)
    raw = model.predict_proba(decision_x)[:, 1]
    raw_brier = metrics(decision_y, raw)["brier_score"]
    report = {"method": "none", "raw_brier": raw_brier, "calibrated_brier": None,
              "fit_count": len(fit_rows), "assessment_count": len(decision_rows),
              "reason": "Calibration fitting subset needs at least 20 observations per class"}
    counts = np.bincount(fit_y, minlength=2)
    if counts.min() < 20:
        return None, raw, report
    fit_p = np.clip(model.predict_proba(fit_x)[:, 1], 1e-7, 1 - 1e-7)
    logits = np.log(fit_p / (1 - fit_p)).reshape(-1, 1)
    platt = LogisticRegression(C=1e6, solver="lbfgs", max_iter=2000, random_state=SEED).fit(logits, fit_y)
    proposed = {"method": "sigmoid_on_logit", "slope": float(platt.coef_[0, 0]),
                "intercept": float(platt.intercept_[0]), "epsilon": 1e-7}
    calibrated = calibrated_probability(raw, proposed)
    candidate_brier = metrics(decision_y, calibrated)["brier_score"]
    report.update(candidate_calibrated_brier=candidate_brier, candidate_parameters=proposed)
    if proposed["slope"] > 0 and raw_brier - candidate_brier >= .001:
        report.update(method=proposed["method"], calibrated_brier=candidate_brier,
                      reason="Independent validation decision subset Brier improves by at least 0.001; positive slope preserves rank")
        return proposed, calibrated, report
    report["reason"] = "Sigmoid did not improve decision-subset Brier by 0.001 with a positive slope; retain raw probabilities"
    return None, raw, report


def _onnx_latency(graph, rows):
    session = ort.InferenceSession(graph.SerializeToString(), providers=["CPUExecutionProvider"])
    sample = rows[:min(len(rows), 256)]
    for row in sample[:5]:
        session.run(["phishing_probability"], {"features": np.asarray([extract_features(row.url)], dtype=np.float32)})
    times = []
    for _ in range(3):
        for row in sample:
            start = time.perf_counter()
            session.run(["phishing_probability"], {"features": np.asarray([extract_features(row.url)], dtype=np.float32)})
            times.append((time.perf_counter() - start) * 1000)
    return {"mean_ms_per_url": statistics.mean(times), "median_ms_per_url": statistics.median(times), "p95_ms_per_url": float(np.percentile(times, 95)),
            "sample_count": len(sample), "repetitions": 3, "includes_feature_extraction": True,
            "scope": "ONNX Runtime CPU on this host, not Android/OPPO hardware"}


def _write_comparison(path, comparisons):
    fields = ["model", "precision", "recall", "f1", "roc_auc", "pr_auc", "false_positive_rate",
              "false_negative_rate", "brier_score", "confusion_matrix", "training_seconds",
              "inference_latency_ms_per_url", "python_size_bytes", "onnx_size_bytes", "onnx_compatible", "onnx_error"]
    with path.open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=fields)
        writer.writeheader()
        for item in comparisons:
            row = {"model": item["name"], **{key: item[key] for key in fields[10:]}}
            row.update({key: item["validation_metrics"][key] for key in fields[1:10]})
            row["confusion_matrix"] = json.dumps(row["confusion_matrix"])
            writer.writerow(row)


def write_report(root: Path, census, split=None, comparisons=None, metadata=None):
    lines = ["# PhishSense URL ML V1 report", "", "## Dataset census", "", "```json",
             json.dumps(census, indent=2), "```", "", "## Domain split census and leakage checks", ""]
    if split:
        lines.extend(["```json", json.dumps(split, indent=2), "```"])
    else:
        lines.append("Not executed: no real labeled URL dataset is available. Domain overlap is unmeasured, not zero.")
    lines.extend(["", "## Exact features", "", f"Schema `{SCHEMA_VERSION}`; {FEATURE_COUNT} features in frozen order:", ""])
    lines.extend(f"{feature['index'] + 1}. `{feature['name']}` — {feature['definition']}" for feature in feature_schema()["features"])
    lines.extend(["", "The full normalization and fixed token contract is in `../artifacts/feature_schema.json`.",
                  "Golden feature vectors are unit fixtures and contain no training labels.", "", "## Candidate models", "",
                  "Logistic Regression (train-fitted StandardScaler), Random Forest, and sklearn HistGradientBoostingClassifier.",
                  "All preprocessing and estimator fitting use TRAIN only. No external URL information is used.", "",
                  "## Validation and selection", "",
                  "The validation set is further partitioned into domain-disjoint calibration-fit and decision subsets (50/50, seed 42).",
                  "Candidate comparison, calibration assessment, and threshold selection use the decision subset. Calibration fits use only its separate fitting subset.",
                  "Choose using validation PR-AUC (average precision), never held-out test performance. The request's test-based selection suggestion would conflict with its locked-test rule.",
                  "Among ONNX/parity-compatible candidates within 0.01 absolute validation PR-AUC of the best compatible candidate, prefer Logistic Regression, then Random Forest, then HistGradientBoosting.",
                  "This simplicity policy does not establish statistically significant differences; no winner is claimed without real results.", ""])
    if comparisons:
        lines.extend(["```json", json.dumps(comparisons, indent=2), "```"])
        lines.extend(["", "Selection uncertainty (validation domains, not test):", "```json",
                      json.dumps(metadata["selection_uncertainty"], indent=2), "```"])
    else:
        lines.append("NOT RUN. No models trained or winner selected.")
    for title, key in (("Calibration", "calibration"), ("Threshold selection", "threshold_selection"),
                       ("Final locked test results", "test_metrics"), ("Latency", "inference_latency"),
                       ("Model size", "model_size_bytes"), ("ONNX parity", "onnx_parity")):
        lines.extend(["", f"## {title}", ""])
        if metadata:
            lines.extend(["```json", json.dumps(metadata[key], indent=2), "```"])
        else:
            lines.append("NOT RUN — requires a real trained model and held-out data.")
    lines.extend(["", "## Known limitations", "",
                  "URL-only signals cannot observe page contents, redirects, domain age, reputation, or novel phishing on legitimate hosts.",
                  "Dataset prevalence, source bias, unseen campaigns, label quality, and temporal drift affect calibration and generalization.",
                  "Unknown PSL suffixes use a conservative last-two-label fallback. Offline PSL version is pinned; future suffix changes are not fetched.",
                  "Chronological splitting purges boundary-spanning domains when at least 80% of rows and both classes remain; otherwise the report explicitly records a group-disjoint fallback.",
                  "Risk thresholds require both target rates to be supported by lower 95% Wilson bounds; an unsupported ordered pair remains null.",
                  "Malformed inputs return no probability. URLs longer than 65,536 code points are rejected rather than silently truncated.",
                  "Unicode length must be ported using code-point counts. IDNA2003, lexical tokenization, percent escaping, and feature order must match exactly in Kotlin.",
                  "Latency is measured on this Python host, not on an Android device. No Android integration or production readiness is claimed.", ""])
    lines.extend(["## Pipeline tests", "",
                  "See `pipeline_test_results.json` for the executed test census. Fixtures validate code and graph plumbing only; real learned-model evaluation/parity is recorded separately above.", ""])
    (root / "reports" / "URL_ML_V1_REPORT.md").write_text("\n".join(lines), encoding="utf-8")


def run_pipeline(paths=None, root=ML_ROOT, dataset_format="internal"):
    root = Path(root)
    artifacts, reports = root / "artifacts", root / "reports"
    artifacts.mkdir(parents=True, exist_ok=True)
    reports.mkdir(parents=True, exist_ok=True)
    if (reports / "test_lock.json").exists():
        raise ValueError("Held-out test already locked for this output directory. Do not tune and rerun against the same test set.")
    paths = [Path(path) for path in paths] if paths is not None else sorted((root / "data" / "raw").glob("*.csv"))
    schema_path = artifacts / "feature_schema.json"
    if schema_path.exists():
        if json.loads(schema_path.read_text(encoding="utf-8")) != feature_schema():
            raise ValueError("Frozen feature schema differs from implementation")
    else:
        write_json(schema_path, feature_schema())
    write_json(artifacts / "feature_test_vectors.json", {
        "purpose": "Golden feature contract fixtures only; not training data or model evaluation",
        "schema_version": SCHEMA_VERSION, "feature_order": feature_schema()["feature_order"],
        "vectors": [{"url": url, "features": extract_features(url)} for url in PARITY_URLS]})
    records, census = load_dataset(paths, dataset_format=dataset_format)
    write_json(reports / "data_census.json", census)
    if not records:
        write_report(root, census)
        return {"dataset_available": False, "models_trained": [], "status": "DATA_REQUIRED", "census": census}
    splits, split_census = split_dataset(records)
    # Refuse to train if validation cannot be subdivided without sharing domains/classes.
    calibration_rows, decision_rows = grouped_partition(splits["validation"], (.5, .5))
    split_census["validation_roles"] = {"calibration_fit_count": len(calibration_rows),
                                       "decision_count": len(decision_rows),
                                       "domain_overlap": len({row.domain for row in calibration_rows} & {row.domain for row in decision_rows})}
    write_processed(splits, root / "data" / "processed")
    write_json(reports / "split_census.json", split_census)
    print(json.dumps(split_census["overlap_checks"], indent=2))
    train_x, train_y = _arrays(splits["train"])
    decision_x, decision_y = _arrays(decision_rows)
    models, comparison, validation_predictions = candidates(), [], {}
    for name, model in models.items():
        print(f"Training {name} on {len(train_y)} TRAIN rows", flush=True)
        start = time.perf_counter()
        model.fit(train_x, train_y)
        seconds = time.perf_counter() - start
        probability = model.predict_proba(decision_x)[:, 1]
        validation_predictions[name] = probability
        item = {"name": name, "validation_metrics": metrics(decision_y, probability),
                "training_seconds": seconds, "python_size_bytes": len(pickle.dumps(model)),
                "inference_latency_ms_per_url": _latency(model, decision_rows)["median_ms_per_url"],
                "onnx_compatible": False, "onnx_size_bytes": None, "onnx_error": None}
        try:
            graph = convert_model(model)
            verify_parity(model, graph)
            item.update(onnx_compatible=True, onnx_size_bytes=len(graph.SerializeToString()))
        except Exception as exc:
            detail = str(exc)
            item["onnx_error"] = (detail if len(detail) <= 1000 else
                                  detail[:400] + f" ... [{len(detail)-800} characters omitted; SHA256={hashlib.sha256(detail.encode()).hexdigest()}] ... " + detail[-400:])
        comparison.append(item)
        print(json.dumps(item), flush=True)
    _write_comparison(reports / "model_comparison.csv", comparison)
    write_json(reports / "validation_metrics.json", comparison)
    print("Selecting and calibrating using VALIDATION only", flush=True)
    selected = choose_model(comparison)
    best_compatible = max((item for item in comparison if item["onnx_compatible"]), key=lambda item: item["validation_metrics"]["pr_auc"])
    uncertainty = selection_uncertainty(decision_y, validation_predictions[selected["name"]],
                                        validation_predictions[best_compatible["name"]], [row.domain for row in decision_rows])
    model = models[selected["name"]]
    calibration, decision_p, calibration_report = _calibrate(model, calibration_rows, decision_rows)
    thresholds = select_thresholds(decision_y, decision_p)
    write_json(reports / "validation_threshold_tradeoffs.json", thresholds)
    graph = convert_model(model, calibration)
    parity = verify_parity(model, graph, calibration)
    schema_hash = hashlib.sha256((artifacts / "feature_schema.json").read_bytes()).hexdigest()
    onnx.helper.set_model_props(graph, {"schema_version": SCHEMA_VERSION, "feature_count": str(FEATURE_COUNT),
                                      "model_version": MODEL_VERSION, "feature_schema_sha256": schema_hash})
    onnx.save_model(graph, artifacts / "phishsense_url_v1.onnx")
    joblib.dump({"model": model, "calibration": calibration, "schema_version": SCHEMA_VERSION}, artifacts / "phishsense_url_v1.joblib")
    metadata = {"model_name": selected["name"], "model_version": MODEL_VERSION, "schema_version": SCHEMA_VERSION,
                "feature_count": FEATURE_COUNT, "feature_schema_sha256": schema_hash, "seed": SEED,
                "threshold_medium": thresholds["threshold_medium"], "threshold_high": thresholds["threshold_high"],
                "threshold_selection": {key: value for key, value in thresholds.items() if key != "tradeoffs"},
                "training_dataset_counts": census, "train_count": len(splits["train"]),
                "validation_count": len(splits["validation"]), "test_count": len(splits["test"]),
                "split_census": split_census, "calibration_method": calibration_report["method"],
                "calibration": calibration_report, "calibration_parameters": calibration,
                "selection_reason": "Best compatible validation PR-AUC, with frozen simplicity preference within 0.01 absolute PR-AUC; no test tuning",
                "selection_uncertainty": uncertainty, "model_parameters": model.named_steps["classifier"].get_params(),
                "onnx_parity": parity, "model_size_bytes": (artifacts / "phishsense_url_v1.onnx").stat().st_size,
                "inference_latency": {"python": _latency(model, decision_rows, calibration), "onnx_cpu": _onnx_latency(graph, decision_rows)},
                "environment": {"python": platform.python_version(), "platform": platform.platform(),
                                "numpy": np.__version__, "sklearn": sklearn.__version__, "tldextract": tldextract.__version__}}
    # Freeze BEFORE inspecting predictions or scores on the held-out TEST set.
    write_json(reports / "test_lock.json", {"status": "locked", "frozen_configuration": metadata,
                                           "test_membership_sha256": hashlib.sha256("\n".join(sorted(row.url for row in splits["test"])).encode()).hexdigest()})
    print("Configuration frozen; evaluating TEST exactly once", flush=True)
    test_x, test_y = _arrays(splits["test"])
    test_p = calibrated_probability(model.predict_proba(test_x)[:, 1], calibration)
    final_metrics = {"binary_at_0_5": metrics(test_y, test_p), "evaluation_count": 1,
                     "medium_operating_point": metrics(test_y, test_p, thresholds["threshold_medium"]) if thresholds["threshold_medium"] is not None else None,
                     "high_operating_point": metrics(test_y, test_p, thresholds["threshold_high"]) if thresholds["threshold_high"] is not None else None}
    metadata["test_metrics"] = final_metrics
    write_json(reports / "final_test_metrics.json", final_metrics)
    write_json(artifacts / "model_metadata.json", metadata)
    write_report(root, census, split_census, comparison, metadata)
    return {"dataset_available": True, "models_trained": list(models), "status": "EXPERIMENTAL_TRAINED",
            "selected_model": selected["name"], "threshold_targets_supported": thresholds["targets_supported"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", nargs="+", type=Path, help="Real UTF-8 CSV files; default ml/data/raw/*.csv")
    parser.add_argument("--dataset-format", choices=("internal", "phiusiil"), default="internal")
    args = parser.parse_args()
    try:
        result = run_pipeline(args.input, dataset_format=args.dataset_format)
        print(json.dumps(result, indent=2))
        return 0 if result["dataset_available"] else 2
    except (ValueError, OSError) as exc:
        parser.exit(2, f"Pipeline stopped: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())

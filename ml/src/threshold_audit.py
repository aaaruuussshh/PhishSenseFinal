"""Validation-only audit of an already fitted model; never opens TEST data."""
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import onnxruntime as ort

from .evaluation import threshold_tradeoffs, wilson_lower
from .features import extract_features
from .onnx_export import calibrated_probability

ROOT = Path(__file__).resolve().parents[1]
DELTA = 8.967451583519193e-7
GUARD = max(1e-4, 100 * DELTA)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def operating_point(y, p, threshold):
    flagged = p >= threshold
    tp = int(np.sum(flagged & (y == 1)))
    fp = int(np.sum(flagged & (y == 0)))
    positives = int(np.sum(y == 1))
    negatives = int(np.sum(y == 0))
    fn = positives - tp
    return {"threshold": float(threshold), "recall": tp / positives,
            "precision": tp / (tp + fp) if tp + fp else 0.,
            "FPR": fp / negatives, "FNR": fn / positives,
            "benign_escalation_count": fp, "phishing_missed_count": fn,
            "classified_count": tp + fp, "escalated_percentage": (tp + fp) / len(y) * 100,
            "recall_wilson_lower_95": wilson_lower(tp, positives),
            "precision_wilson_lower_95": wilson_lower(tp, tp + fp)}


def bands(y, p, medium, high):
    masks = {"LOW": p < medium, "MEDIUM": (p >= medium) & (p < high), "HIGH": p >= high}
    result = {}
    for name, mask in masks.items():
        result[name] = {"count": int(np.sum(mask)), "phishing": int(np.sum(mask & (y == 1))),
                        "benign": int(np.sum(mask & (y == 0)))}
    return result


def table(headers, rows):
    return ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"] + [
        "| " + " | ".join(str(value) for value in row) + " |" for row in rows]


def main():
    artifacts, reports = ROOT / "artifacts", ROOT / "reports"
    metadata_path = artifacts / "model_metadata.json"
    meta = json.loads(metadata_path.read_text(encoding="utf-8"))
    if meta["model_name"] != "logistic_regression" or meta["feature_count"] != 38:
        raise ValueError("Expected frozen 38-feature Logistic Regression model")
    model_files = [artifacts / name for name in (
        "phishsense_url_v1.joblib", "phishsense_url_v1.onnx", "feature_schema.json")]
    model_files.append(ROOT / "src" / "features.py")
    frozen_hashes = {str(path.relative_to(ROOT)): sha(path) for path in model_files}
    validation = ROOT / "data" / "processed" / "validation.csv"
    with validation.open(encoding="utf-8", newline="") as source:
        rows = list(csv.DictReader(source))
    y = np.asarray([int(row["label"]) for row in rows], dtype=np.int64)
    expected = meta["split_census"]["splits"]["validation"]
    if len(rows) != expected["count"] or int(y.sum()) != expected["label_counts"]["1"]:
        raise ValueError("Validation census differs from frozen metadata")
    x = np.asarray([extract_features(row["url"]) for row in rows], dtype=np.float32)
    saved = joblib.load(artifacts / "phishsense_url_v1.joblib")
    if saved["model"].named_steps["classifier"].__class__.__name__ != "LogisticRegression":
        raise ValueError("Unexpected saved classifier")
    if saved["calibration"] != meta["calibration_parameters"]:
        raise ValueError("Saved model calibration differs from frozen metadata")
    p = calibrated_probability(saved["model"].predict_proba(x)[:, 1], saved["calibration"])
    session = ort.InferenceSession(str(artifacts / "phishsense_url_v1.onnx"), providers=["CPUExecutionProvider"])
    onnx_p = session.run(["phishing_probability"], {"features": x})[0].astype(np.float64)
    actual_delta = float(np.max(np.abs(p - onnx_p)))
    points = threshold_tradeoffs(y, p)
    percentiles = [0, 1, 5, 10, 25, 50, 75, 90, 95, 99, 100]
    names = ["min", "p01", "p05", "p10", "p25", "p50", "p75", "p90", "p95", "p99", "max"]
    distributions = {name: dict(zip(names, np.percentile(p[y == label], percentiles).tolist()))
                     for name, label in (("PHISHING", 1), ("BENIGN", 0))}
    edges = [0, .1, .25, .5, .75, .9, .95, .99, .999, .9999, 1.]
    histograms = {name: np.histogram(p[y == label], bins=edges)[0].tolist()
                  for name, label in (("PHISHING", 1), ("BENIGN", 0))}
    medium_candidates = []
    for target in (.99, .995, .999):
        # Diagnostic target frontier, not the operational selection rule.
        point = max((r for r in points if r["recall"] >= target), key=lambda r: r["threshold"])
        medium_candidates.append({"target": target, **operating_point(y, p, point["threshold"])})
    high_candidates = []
    for target in (.95, .975, .99, .995):
        qualified = [r for r in points if r["precision"] >= target]
        point = min(qualified, key=lambda r: r["threshold"]) if qualified else None
        high_candidates.append({"target": target, "attainable": point is not None,
                                **(operating_point(y, p, point["threshold"]) if point else {})})
    anchors = [operating_point(y, p, t) for t in (.001, .005, .01, .02, .025, .045, .048, .05, .051, .1, .2, .5, .9, .95, .99)]
    # Round thresholds reduce dependence on a single score. MEDIUM is a workload
    # compromise, not a guarantee of the lowest possible false negative count.
    medium, high = .048, .95
    selected_medium = operating_point(y, p, medium)
    selected_high = operating_point(y, p, high)
    selected_bands = bands(y, p, medium, high)
    onnx_bands = bands(y, onnx_p, medium, high)
    python_labels = np.where(p < medium, 0, np.where(p < high, 1, 2))
    onnx_labels = np.where(onnx_p < medium, 0, np.where(onnx_p < high, 1, 2))
    disagreements = int(np.sum(python_labels != onnx_labels))
    required_gap = max(GUARD, 100 * actual_delta)
    defendable = (selected_medium["recall"] >= .995 and selected_high["precision"] >= .995
                  and high - medium >= required_gap and disagreements == 0
                  and min(float(np.min(np.abs(p - medium))), float(np.min(np.abs(p - high)))) >= required_gap)
    verdict = "VALIDATION_SUPPORTED_PROVISIONAL_THRESHOLDS" if defendable else "THRESHOLD_DESIGN_UNRESOLVED"
    medium_options = [(f"recall_{r['target']}", r["threshold"]) for r in medium_candidates] + [("rounded_operational", medium)]
    high_options = [(f"precision_{r['target']}", r["threshold"]) for r in high_candidates if r["attainable"]] + [("strong_score_0.95", high)]
    pairs, rejected = [], []
    for medium_name, mt in medium_options:
        for high_name, ht in high_options:
            entry = {"medium_name": medium_name, "high_name": high_name,
                     "threshold_medium": mt, "threshold_high": ht, "gap": ht - mt}
            if ht - mt < required_gap:
                rejected.append(entry)
                continue
            pairs.append({**entry, "bands": bands(y, p, mt, ht)})
    audit = {"scope": "Entire existing VALIDATION only; descriptive and threshold selection",
             "executed_at_utc": datetime.now(timezone.utc).isoformat(),
             "validation_count": len(y), "phishing_count": int(y.sum()), "benign_count": int(np.sum(y == 0)),
             "validation_sha256": sha(validation), "frozen_artifact_hashes": frozen_hashes,
             "distributions": distributions, "histogram_edges": edges, "histograms": histograms,
             "medium_candidates": medium_candidates, "high_candidates": high_candidates,
             "round_threshold_tradeoffs": anchors, "viable_pairs": pairs, "rejected_pairs": rejected,
             "selected_medium": selected_medium, "selected_high": selected_high,
             "selected_bands": selected_bands, "selected_onnx_bands": onnx_bands,
             "frozen_onnx_max_delta": DELTA, "validation_onnx_max_delta": actual_delta,
             "minimum_gap": required_gap, "threshold_gap": high - medium,
             "selected_band_disagreements": disagreements,
             "rejected_initial_medium_0_05_onnx_boundary_disagreements": int(np.sum((p >= .05) != (onnx_p >= .05))),
             "boundary_distance_python": {"medium": float(np.min(np.abs(p - medium))),
                                          "high": float(np.min(np.abs(p - high)))},
             "verdict": verdict, "metadata_updated": defendable,
             "test_set_touched": False, "model_retrained": False}
    lines = ["# Threshold audit V1", "", "## Scope and frozen inputs", "",
             f"Validation has {len(y):,} URLs: {int(y.sum()):,} phishing and {int(np.sum(y == 0)):,} benign.",
             "The saved Logistic Regression and its saved calibration (none) are unchanged.",
             "All scores use the frozen 38 URL-only features. Only validation.csv is opened for labeled scoring.",
             "No TEST CSV, test predictions, test metrics file, or test lock is opened by this audit.",
             "The existing report and model metadata were read as requested; their historical TEST section did not enter this analysis.",
             "The entire existing validation split is used here, including the former calibration-fit subset.",
             "This reused validation is not a fresh independent performance estimate. No model selection or calibration fitting occurs.",
             "", "### Identity hashes", "", "```json", json.dumps(frozen_hashes, indent=2), "```",
             f"Validation CSV SHA256: `{sha(validation)}`.", "", "## Probability distributions", "",
             "Python probabilities; NumPy linear percentile interpolation. Values near 1 are retained without rounding to 1.", ""]
    lines += table(["Percentile", "Phishing", "Benign"], [[name, repr(distributions["PHISHING"][name]),
                                                            repr(distributions["BENIGN"][name])] for name in names])
    lines += ["", "### Histogram counts", "", "Bins include the lower edge and exclude the upper edge, except the last bin includes 1.0.", ""]
    lines += table(["Score bin", "Phishing", "Benign"], [[f"{edges[i]}–{edges[i+1]}", histograms["PHISHING"][i],
                                                          histograms["BENIGN"][i]] for i in range(len(edges)-1)])
    lines += ["", "## MEDIUM recall candidates", "",
              "Highest empirical score boundary meeting each requested recall target, ties handled as a group.",
              "These are diagnostic frontier points; the operational recommendation is selected separately.", ""]
    lines += table(["Recall target", "Threshold", "Recall", "Precision", "FPR", "FNR", "Benign escalated", "Phishing missed", "All URLs escalated %"],
                   [[r[k] for k in ("target", "threshold", "recall", "precision", "FPR", "FNR", "benign_escalation_count", "phishing_missed_count", "escalated_percentage")]
                    for r in medium_candidates])
    lines += ["", "## HIGH precision candidates", "",
              "Lowest observed score boundary meeting each empirical precision target. Precision need not be monotone in threshold.",
              "These dataset-specific frontiers are not calibrated confidence guarantees; HIGH must also exceed MEDIUM by the guard.", ""]
    lines += table(["Precision target", "Threshold", "Precision", "Recall", "FPR", "Classified HIGH"],
                   [[r[k] for k in ("target", "threshold", "precision", "recall", "FPR", "classified_count")] for r in high_candidates if r["attainable"]])
    lines += ["", "## Rounded operational trade-offs", ""]
    lines += table(["Threshold", "Recall", "Precision", "FPR", "Benign escalated", "Phishing missed", "All URLs escalated %"],
                   [[r[k] for k in ("threshold", "recall", "precision", "FPR", "benign_escalation_count", "phishing_missed_count", "escalated_percentage")] for r in anchors])
    lines += ["", "## Numerical safety", "",
              f"Original fixed-fixture max delta: {DELTA!r}; required guard: max(1e-4,100×delta) = {GUARD!r}.",
              f"Existing ONNX also scored only VALIDATION: measured max delta {actual_delta!r}.",
              f"Guard using the larger of original and validation deltas: {required_gap!r}.",
              f"Recommended gap: {high-medium!r}; Python/ONNX selected band disagreements: {disagreements}.",
              "Measured maximum deltas are observations, not a proof of a global error bound on future URLs.",
              "Threshold separation does not by itself guarantee identical routing close to either individual boundary.",
              "", "## Every viable pair in the evaluated candidate set", "",
              "Candidate set: three recall-frontier MEDIUM points plus rounded 0.048, crossed with four precision-frontier HIGH points plus strong-score 0.95.",
              "Viability here means ordered numerical separation meeting the guard; it does not mean an acceptable escalation workload.",
              "Band rules: LOW p < MEDIUM; MEDIUM MEDIUM ≤ p < HIGH; HIGH p ≥ HIGH.", ""]
    headers = ["MEDIUM", "HIGH", "Gap", "LOW", "MEDIUM band", "HIGH band", "LOW phishing / PHISHING_ROUTED_LOW", "MEDIUM phishing", "HIGH phishing", "LOW benign", "MEDIUM benign", "HIGH benign"]
    pair_rows = []
    for entry in pairs:
        b = entry["bands"]
        pair_rows.append([entry["threshold_medium"], entry["threshold_high"], entry["gap"],
                          *[b[name]["count"] for name in ("LOW", "MEDIUM", "HIGH")],
                          *[b[name]["phishing"] for name in ("LOW", "MEDIUM", "HIGH")],
                          *[b[name]["benign"] for name in ("LOW", "MEDIUM", "HIGH")]])
    lines += table(headers, pair_rows)
    lines += ["", "### Rejected candidate pairs", ""]
    lines += table(["MEDIUM", "HIGH", "Gap", "Reason"], [[r["threshold_medium"], r["threshold_high"], r["gap"], "Ordering or numerical gap fails"] for r in rejected])
    lines += ["", "## Provisional operational recommendation", "",
              f"Verdict: **{verdict}**. MEDIUM = {medium}; HIGH = {high}.",
              "MEDIUM 0.048 is a rounded workload compromise: it catches more phishing than the 99.5% frontier while escalating few benign URLs. The initially considered 0.05 produced one Python/ONNX routing disagreement; lowering it to 0.048 catches one additional phishing URL and escalates 18 additional benign URLs. Both selected boundaries have nearest observed Python scores farther away than the stricter numerical guard.",
              "Reducing MEDIUM to 0.02 catches three additional phishing URLs but escalates 474 additional benign URLs; 0.01 catches 16 additional but escalates 1,597 additional benign URLs versus 0.048.",
              "The 99.9% recall frontier escalates about 74.5% of benign URLs. It remains documented, not silently treated as operationally acceptable.",
              "No backend cost/capacity budget was supplied. The compromise is an explicit engineering recommendation, not a claim that 68 missed phishing URLs are harmless or optimal.",
              "HIGH 0.95 represents a strong local score and observed precision 1.0 while keeping uncertain escalated scores in MEDIUM.",
              "A lower HIGH frontier at 0.1907 meets empirical 99.5% precision on this corpus but has a low raw score; the recommendation uses the more conservative 0.95 boundary.",
              "Raw scores are not calibrated posterior guarantees. The known root-path/HTTPS source bias remains a deployment limitation.",
              "", "### Recommended operating points (including uncertainty)", "", "```json",
              json.dumps({"medium": selected_medium, "high": selected_high, "python_bands": selected_bands,
                          "onnx_bands": onnx_bands, "nearest_boundary_distance": audit["boundary_distance_python"]}, indent=2), "```",
              "Recall targets above are empirical. The recommended MEDIUM lower 95% Wilson bound does not certify 99.5% population recall.",
              "", "## Metadata and historical evaluation", "",
              "Only current threshold fields and threshold-audit provenance in model_metadata.json are updated when the recommendation passes the validation and numerical criteria.",
              "The previous threshold selection is retained as history. Existing embedded test_metrics remain unchanged and refer to the OLD frozen thresholds.",
              "The frozen test metrics files, test lock, training report, model bytes, feature schema, Android and backend are not modified.",
              "No TEST performance for the new pair is reported or inferred.", ""]
    if any(sha(path) != frozen_hashes[str(path.relative_to(ROOT))] for path in model_files):
        raise ValueError("A frozen model/feature artifact changed during the audit")
    if defendable:
        previous = meta.get("threshold_audit_v1", {}).get("previous_threshold_selection") or {
            key: meta[key] for key in ("threshold_medium", "threshold_high", "threshold_selection")}
        meta["threshold_medium"], meta["threshold_high"] = medium, high
        meta["threshold_selection"] = {"threshold_medium": medium, "threshold_high": high,
            "targets_supported": True, "scope": "Entire existing VALIDATION split only",
            "method": "Rounded escalation workload compromise; conservative strong-score HIGH; numerical guard",
            "medium_operating_point": selected_medium, "high_operating_point": selected_high,
            "empirical_medium_recall_target": .995, "empirical_high_precision_target": .995,
            "population_rate_guarantee": False, "minimum_threshold_gap": required_gap,
            "threshold_gap": high - medium, "reason": verdict}
        meta["threshold_audit_v1"] = {"report": "ml/reports/THRESHOLD_AUDIT_V1.md",
            "executed_at_utc": audit["executed_at_utc"], "validation_sha256": audit["validation_sha256"],
            "previous_threshold_selection": previous, "new_thresholds_test_evaluated": False,
            "historical_test_metrics_apply_to_previous_thresholds": True,
            "verdict": verdict, "selected_bands": selected_bands,
            "original_onnx_max_delta": DELTA, "validation_onnx_max_delta": actual_delta,
            "selected_band_disagreements": disagreements, "deployment_readiness_claimed": False}
        metadata_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    (reports / "THRESHOLD_AUDIT_V1.md").write_text("\n".join(lines), encoding="utf-8")
    (reports / "threshold_audit_v1.json").write_text(json.dumps(audit, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({key: audit[key] for key in ("distributions", "medium_candidates", "high_candidates", "selected_medium", "selected_high", "selected_bands", "threshold_gap", "validation_onnx_max_delta", "selected_band_disagreements", "verdict")}, indent=2))


if __name__ == "__main__":
    main()

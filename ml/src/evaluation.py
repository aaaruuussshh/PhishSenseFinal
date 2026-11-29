"""Metrics and conservative operating points from validation probabilities only."""
import math

import numpy as np
from sklearn.metrics import (average_precision_score, brier_score_loss, confusion_matrix,
                             f1_score, precision_score, recall_score, roc_auc_score)


def validate_probabilities(labels, probabilities):
    if not np.all(np.isin(np.asarray(labels), [0, 1])):
        raise ValueError("Labels must be exactly 0 or 1")
    y, p = np.asarray(labels, dtype=np.int64), np.asarray(probabilities, dtype=np.float64)
    if y.ndim != 1 or p.ndim != 1 or len(y) != len(p) or not len(y):
        raise ValueError("Nonempty matching one-dimensional labels/probabilities required")
    if set(y.tolist()) != {0, 1}:
        raise ValueError("Both phishing and benign labels are required")
    if not np.all(np.isfinite(p)) or np.any((p < 0) | (p > 1)):
        raise ValueError("Probabilities must be finite and in [0, 1]")
    return y, p


def metrics(labels, probabilities, threshold=.5) -> dict:
    if not math.isfinite(threshold) or not 0 <= threshold <= 1:
        raise ValueError("Threshold must be finite and in [0, 1]")
    y, p = validate_probabilities(labels, probabilities)
    predicted = p >= threshold
    tn, fp, fn, tp = confusion_matrix(y, predicted, labels=[0, 1]).ravel().tolist()
    return {"threshold": float(threshold), "precision": float(precision_score(y, predicted, zero_division=0)),
            "recall": float(recall_score(y, predicted)), "f1": float(f1_score(y, predicted, zero_division=0)),
            "roc_auc": float(roc_auc_score(y, p)), "pr_auc": float(average_precision_score(y, p)),
            "pr_auc_definition": "average_precision (non-interpolated PR area)",
            "false_positive_rate": fp / (fp + tn), "false_negative_rate": fn / (fn + tp),
            "confusion_matrix": [[tn, fp], [fn, tp]], "brier_score": float(brier_score_loss(y, p))}


def wilson_lower(successes: int, total: int, z=1.959963984540054) -> float:
    """Lower limit of the two-sided 95% Wilson interval."""
    if not total:
        return 0.0
    proportion = successes / total
    return (proportion + z*z/(2*total) - z * math.sqrt(proportion*(1-proportion)/total + z*z/(4*total*total))) / (1 + z*z/total)


def threshold_tradeoffs(labels, probabilities) -> list[dict]:
    y, p = validate_probabilities(labels, probabilities)
    order = np.argsort(-p, kind="stable")
    sorted_p, sorted_y = p[order], y[order]
    ends = np.r_[np.flatnonzero(sorted_p[:-1] != sorted_p[1:]), len(p)-1]
    positive_total, negative_total = int(y.sum()), int((y == 0).sum())
    cumulative = np.cumsum(sorted_y)
    points = []
    for end in ends:
        tp, count = int(cumulative[end]), int(end + 1)
        fp = count - tp
        points.append({"threshold": float(sorted_p[end]), "precision": tp / count,
                       "recall": tp / positive_total, "false_positive_rate": fp / negative_total,
                       "predicted_phishing_count": count, "phishing_support": positive_total,
                       "precision_wilson_lower_95": wilson_lower(tp, count),
                       "recall_wilson_lower_95": wilson_lower(tp, positive_total)})
    return sorted(points, key=lambda point: point["threshold"])


def select_thresholds(labels, probabilities) -> dict:
    points = threshold_tradeoffs(labels, probabilities)
    medium_candidates = [point for point in points if point["recall_wilson_lower_95"] >= .95]
    medium = max(medium_candidates, key=lambda point: point["threshold"], default=None)
    high_candidates = [point for point in points if point["precision_wilson_lower_95"] >= .90
                       and (medium is None or point["threshold"] > medium["threshold"])]
    high = min(high_candidates, key=lambda point: point["threshold"], default=None)
    empirical_medium = max((point for point in points if point["recall"] >= .95),
                           key=lambda point: point["threshold"], default=None)
    empirical_high = min((point for point in points if point["precision"] >= .90 and
                          (empirical_medium is None or point["threshold"] > empirical_medium["threshold"])),
                         key=lambda point: point["threshold"], default=None)
    supported = medium is not None and high is not None
    return {"threshold_medium": medium["threshold"] if supported else None,
            "threshold_high": high["threshold"] if supported else None,
            "targets_supported": supported,
            "method": "Highest recall-qualified medium and lowest precision-qualified high threshold; 95% Wilson lower bounds must meet .95 recall/.90 precision; medium < high.",
            "medium_operating_point": medium, "high_operating_point": high,
            "empirical_medium_operating_point": empirical_medium, "empirical_high_operating_point": empirical_high,
            "reason": "Validation supports the ordered target pair" if supported else
                      "Validation cannot support both ordered targets with 95% Wilson bounds; no risk thresholds forced",
            "tradeoffs": points}


def choose_model(candidates: list[dict]) -> dict:
    eligible = [candidate for candidate in candidates if candidate["onnx_compatible"]]
    if not eligible:
        raise ValueError("No candidate passed ONNX conversion and probability parity")
    best = max(candidate["validation_metrics"]["pr_auc"] for candidate in eligible)
    nearby = [candidate for candidate in eligible if candidate["validation_metrics"]["pr_auc"] >= best - .01]
    # Frozen simplicity order, with recall/FPR/Brier/latency/size breaking any same-rank tie.
    rank = {"logistic_regression": 0, "random_forest": 1, "hist_gradient_boosting": 2}
    return min(nearby, key=lambda c: (rank[c["name"]], -c["validation_metrics"]["recall"],
                                    c["validation_metrics"]["false_positive_rate"],
                                    c["validation_metrics"]["brier_score"],
                                    c["inference_latency_ms_per_url"], c["onnx_size_bytes"]))


def selection_uncertainty(labels, selected_p, best_p, domains, repetitions=200, seed=42):
    """Paired registered-domain bootstrap on validation decision rows, never TEST."""
    y, chosen = validate_probabilities(labels, selected_p)
    _, best = validate_probabilities(labels, best_p)
    if len(domains) != len(y):
        raise ValueError("Domain IDs must align with validation rows")
    groups = {domain: [] for domain in sorted(set(domains))}
    for index, domain in enumerate(domains):
        groups[domain].append(index)
    keys = list(groups)
    rng = np.random.default_rng(seed)
    deltas = []
    for _ in range(repetitions):
        sampled = rng.integers(0, len(keys), size=len(keys))
        indices = [index for key_index in sampled for index in groups[keys[key_index]]]
        if len(set(y[indices].tolist())) != 2:
            continue
        deltas.append(float(average_precision_score(y[indices], chosen[indices]) - average_precision_score(y[indices], best[indices])))
    if len(deltas) < 20:
        return {"status": "insufficient_bootstrap_support", "valid_repetitions": len(deltas), "superiority_claimed": False}
    lower, upper = map(float, np.quantile(deltas, [.025, .975]))
    return {"method": "paired registered-domain bootstrap on validation decision subset", "seed": seed,
            "valid_repetitions": len(deltas), "selected_minus_best_pr_auc_interval_95": [lower, upper],
            "difference_distinguishable_from_zero": lower > 0 or upper < 0,
            "superiority_claimed": False,
            "interpretation": "Operational selection uses compatibility and simplicity; this is not a claim that the selected candidate is statistically superior"}

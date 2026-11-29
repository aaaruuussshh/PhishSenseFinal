"""Compare recent-data, source-balanced, and query-independent V5 candidates."""

import argparse
from collections import Counter
import time

import joblib
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.feature_extraction.text import HashingVectorizer

from train import (
    ARTIFACTS, ML, REPORTS, Evaluation, candidate_rank, checksum, fit_lexical,
    lexical_scores, load_data, load_protocol, metrics, predict_bundle, save_json,
)
from signals import EXPANDED_NAMES, expanded_features
from ml.src.features_v3 import FEATURE_NAMES, extract_features


def source_weights(data):
    train = data.roles["train"]
    groups = [(data.sources[index], int(data.labels[index])) for index in train]
    target = Counter(groups)
    average = train.size / len(target)
    by_group = {group: np.clip(np.sqrt(average / count), 0.25, 2.3) for group, count in target.items()}
    factors = np.array([by_group[group] for group in groups])
    weights = np.ones(len(data.urls), dtype=np.float64)
    weights[train] = factors / factors.mean()
    return weights


def part_vectorizer():
    def view(size, grams):
        return HashingVectorizer(
            analyzer="char", ngram_range=grams, n_features=size, alternate_sign=False,
            binary=True, norm="l2", dtype=np.float64, lowercase=False,
        )
    return ((view(2 ** 18, (2, 5)), 1.00), (view(2 ** 18, (3, 5)), 0.60), (view(2 ** 17, (2, 4)), 0.42))


def measure(calibrator, evaluator, scores, cap, gate):
    threshold, limits = calibrator.calibrate(scores[0], cap)
    decision = evaluator.evaluate(scores[1], threshold)
    return {
        "calibration_cap": cap, "calibration_source_cutoffs": limits,
        "calibration": calibrator.evaluate(scores[0], threshold),
        "decision": decision,
        "decision_at_0_5": metrics(evaluator.labels, scores[1], 0.5),
        "decision_rank": list(candidate_rank(decision, gate)),
    }


def run(revision, name):
    started = time.monotonic()
    protocol, census, dataset = load_protocol(revision)
    goal, seed = protocol["goal"], protocol["seed"]
    data = load_data(dataset, expanded_features, len(EXPANDED_NAMES))
    train, calibration, decision = (data.roles[role] for role in ("train", "calibration", "decision"))
    groups = (calibration, decision)
    calibrator = Evaluation(data, calibration, goal)
    evaluator = Evaluation(data, decision, goal)
    weights = source_weights(data)
    reference_urls = [data.urls[index] for index in decision]

    v4_path = ML / "artifacts" / "phishsense_url_v4.joblib"
    v4 = joblib.load(v4_path)
    reference_matrix = np.asarray([extract_features(url) for url in reference_urls], dtype=np.float32)
    v4_scores = v4["model"].predict_proba(reference_matrix[:, v4["retained_v3_indices"]])[:, 1]
    baseline = evaluator.evaluate(v4_scores, 0.1629)
    initial = joblib.load(ARTIFACTS / "v5_initial.joblib")
    initial_result = evaluator.evaluate(
        predict_bundle(initial, reference_urls, reference_matrix), initial["threshold"],
    )
    print(
        f"Same decision URLs, V4 {baseline['overall']['balanced_accuracy']:.2%} balanced, "
        f"initial V5 {initial_result['overall']['balanced_accuracy']:.2%} balanced.",
        flush=True,
    )

    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    results = {}
    best = None
    best_bundle = None
    selected = None

    def compare(label, scores, structure, feature_set, vector=None, lexical_model=None, lexical_weight=0.0):
        nonlocal best, best_bundle, selected
        for cap in (0.10, 0.09):
            candidate = f"{label}@{int(100 * cap)}"
            result = measure(calibrator, evaluator, scores, cap, goal)
            results[candidate] = result
            evaluation = result["decision"]
            overall = evaluation["overall"]
            rank = tuple(result["decision_rank"])
            print(
                f"{candidate}: accuracy={overall['accuracy']:.2%}, balanced={overall['balanced_accuracy']:.2%}, "
                f"recall={overall['phishing_recall']:.2%}, benign escalation={overall['benign_escalation']:.2%}, "
                f"worst source recall={rank[2]:.2%}, worst source benign escalation={-rank[4]:.2%}.",
                flush=True,
            )
            if best is None or rank > best:
                best = rank
                selected = candidate
                best_bundle = {
                    "candidate": candidate, "threshold": evaluation["threshold"],
                    "structure_model": structure, "feature_set": feature_set,
                    "feature_order": EXPANDED_NAMES if feature_set == "expanded" else FEATURE_NAMES,
                    "lexical_weight": lexical_weight,
                    "vectorizer": vector if lexical_weight else None,
                    "lexical_model": lexical_model if lexical_weight else None,
                    "corpus_sha256": census["corpus_sha256"], "protocol_sha256": census["protocol_sha256"],
                    "deployment_approved": False,
                }

    print(f"Fitting query-independent gradient boosting on {train.size:,} URLs.", flush=True)
    boosted = HistGradientBoostingClassifier(
        max_iter=200, max_leaf_nodes=47, min_samples_leaf=32, max_features=0.9,
        l2_regularization=1.5, early_stopping=False, random_state=seed,
    )
    boosted.fit(data.features[train], data.labels[train], sample_weight=weights[train])
    structured_scores = tuple(boosted.predict_proba(data.features[group])[:, 1] for group in groups)
    compare("component_boost", structured_scores, boosted, "expanded")

    print("Fitting a source-balanced sparse URL classifier.", flush=True)
    vector, sparse = fit_lexical(data, seed, sample_weight=weights, epochs=4, alpha=0.000004)
    sparse_scores = tuple(lexical_scores(vector, sparse, data.urls, group) for group in groups)
    compare("source_balanced_sparse", sparse_scores, None, "frozen_v3", vector, sparse, 1)
    compare(
        "balanced_sparse_blend", tuple(0.25 * left + 0.75 * right for left, right in zip(structured_scores, sparse_scores)),
        boosted, "expanded", vector, sparse, 0.75,
    )

    print("Fitting host and path character features in separate views.", flush=True)
    vector, sparse = fit_lexical(data, seed, part_vectorizer(), weights, epochs=4, alpha=0.000003)
    part_scores = tuple(lexical_scores(vector, sparse, data.urls, group) for group in groups)
    for weight in (0.65, 0.85, 1.0):
        combined_scores = tuple((1 - weight) * left + weight * right for left, right in zip(structured_scores, part_scores))
        compare(f"part_lexical_{int(weight * 100)}", combined_scores, boosted, "expanded", vector, sparse, weight)

    bundle_path = ARTIFACTS / f"{name}.joblib"
    temporary = bundle_path.with_suffix(".part")
    joblib.dump(best_bundle, temporary, compress=3)
    temporary.replace(bundle_path)
    report = {
        "run": name, "revision": revision, "developed_on": census["corpus_sha256"], "goal": goal,
        "frozen_v4_artifact_sha256": checksum(v4_path), "frozen_v4_on_v5_decision": baseline,
        "initial_v5_on_same_decision": initial_result, "candidates": results, "selected": selected,
        "selected_artifact_sha256": checksum(bundle_path), "sealed_confirmation_opened": False,
        "wall_seconds": round(time.monotonic() - started, 1),
    }
    save_json(REPORTS / f"{name}.json", report)
    print(f"Selected {selected}. Research artifact and metrics saved.", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revision", choices=["expanded", "enriched"], default="expanded")
    parser.add_argument("--name", default="v5_expanded")
    arguments = parser.parse_args()
    run(arguments.revision, arguments.name)

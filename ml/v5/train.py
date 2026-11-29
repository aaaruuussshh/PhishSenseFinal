"""Fit and compare V5 research candidates using only grouped development data."""

import argparse
from array import array
import csv
from dataclasses import dataclass
from hashlib import file_digest
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from prepare import ML, ROOT, dataset_paths, group_role, normalize
from ml.src.features_v3 import FEATURE_COUNT, FEATURE_NAMES, extract_features
from signals import expanded_features, lexical_components

import joblib
import numpy as np
from scipy.sparse import hstack
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.linear_model import LogisticRegression, SGDClassifier
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


ARTIFACTS = ROOT / "artifacts" / "local"
REPORTS = ROOT / "reports"
BATCH = 2048
PORT_PATTERN = re.compile(r":\d+$")
DIGIT_RUN = re.compile(r"[0-9]+")


@dataclass
class Data:
    urls: list
    labels: np.ndarray
    sources: np.ndarray
    domains: np.ndarray
    deep: np.ndarray
    query: np.ndarray
    roles: dict
    features: np.ndarray


def checksum(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def save_json(path, contents):
    temporary = path.with_suffix(".part")
    temporary.write_text(json.dumps(contents, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temporary.replace(path)


def load_data(path, feature_extractor=extract_features, feature_count=FEATURE_COUNT):
    urls, labels, sources, domains, deep, query = [], [], [], [], [], []
    features = array("f")
    roles = {"train": [], "calibration": [], "decision": []}
    roles_by_domain = {}
    with path.open(encoding="utf-8", newline="") as source:
        for index, row in enumerate(csv.DictReader(source)):
            domain, role = row["domain"], row["role"]
            expected_role = "decision" if row["source"] == "later_phishtank" else group_role(domain)
            if role != expected_role or roles_by_domain.setdefault(domain, role) != role:
                raise ValueError(f"Invalid domain split at row {index + 2}")
            urls.append(row["url"])
            labels.append(int(row["label"]))
            sources.append(row["source"])
            domains.append(domain)
            deep.append(row["deep"] == "1")
            query.append(row["query"] == "1")
            roles[role].append(index)
            features.extend(feature_extractor(row["url"]))
            if (index + 1) % 40000 == 0:
                print(f"Structure extracted for {index + 1:,} URLs.", flush=True)
    return Data(
        urls, np.asarray(labels, dtype=np.int8), np.asarray(sources, dtype=object),
        np.asarray(domains, dtype=object), np.asarray(deep), np.asarray(query),
        {role: np.array(indices) for role, indices in roles.items()},
        np.frombuffer(features, dtype=np.float32).reshape(-1, feature_count),
    )


def rate(numerator, denominator):
    return numerator / denominator if denominator else None


def metrics(labels, scores, threshold):
    positive = labels == 1
    escalated = scores >= threshold
    tp = int(np.count_nonzero(escalated & positive))
    fp = int(np.count_nonzero(escalated & ~positive))
    positives = int(np.count_nonzero(positive))
    fn, tn = positives - tp, labels.size - positives - fp
    recall, fpr = rate(tp, positives), rate(fp, fp + tn)
    return {
        "rows": labels.size, "tp": tp, "fp": fp, "tn": tn, "fn": fn,
        "accuracy": rate(tp + tn, labels.size),
        "balanced_accuracy": (recall + 1 - fpr) / 2 if recall is not None and fpr is not None else None,
        "phishing_recall": recall, "benign_escalation": fpr, "precision": rate(tp, tp + fp),
    }


class Evaluation:
    def __init__(self, data, indices, goal):
        self.labels = data.labels[indices]
        sources = data.sources[indices]
        self.domains = data.domains[indices]
        self.goal = goal
        self.sources = {}
        for source in sorted(set(sources)):
            subset = sources == source
            self.sources[source] = (
                subset,
                len(set(self.domains[subset & (self.labels == 0)])),
                len(set(self.domains[subset & (self.labels == 1)])),
            )
        self.strata = {"root": ~data.deep[indices], "deep_link": data.deep[indices], "query": data.query[indices]}

    def calibrate(self, scores, cap):
        minimum = self.goal["minimum_domains_for_source_gate"]
        limits = {}
        for source, (subset, negatives, _) in self.sources.items():
            if negatives >= minimum:
                values = np.sort(scores[subset & (self.labels == 0)])[::-1]
                allowed = int(values.size * cap)
                limits[source] = float(np.nextafter(float(values[allowed]), np.inf))
        if not limits:
            raise ValueError("No benign calibration source meets the independent-domain minimum")
        return max(limits.values()), limits

    def recall_cutoff(self, scores, target):
        minimum = self.goal["minimum_domains_for_source_gate"]
        limits = {}
        for source, (subset, _, positives) in self.sources.items():
            if positives >= minimum:
                values = np.sort(scores[subset & (self.labels == 1)])[::-1]
                required = int(np.ceil(values.size * target))
                limits[source] = float(values[required - 1])
        if not limits:
            raise ValueError("No phishing calibration source meets the independent-domain minimum")
        return min(limits.values()), limits

    def evaluate(self, scores, threshold):
        overall = metrics(self.labels, scores, threshold)
        if np.unique(self.labels).size == 2:
            overall["roc_auc"] = float(roc_auc_score(self.labels, scores))
            overall["average_precision"] = float(average_precision_score(self.labels, scores))
        results = {}
        gates = {}
        minimum = self.goal["minimum_domains_for_source_gate"]
        for source, (subset, negatives, positives) in self.sources.items():
            result = metrics(self.labels[subset], scores[subset], threshold)
            result.update(benign_domains=negatives, phishing_domains=positives)
            results[source] = result
            gates[source] = {}
            if negatives >= minimum:
                gates[source]["benign"] = result["benign_escalation"] <= self.goal["benign_escalation_maximum"]
            if positives >= minimum:
                gates[source]["phishing"] = result["phishing_recall"] >= self.goal["phishing_recall_minimum"]
        strata = {}
        for name, subset in self.strata.items():
            result = metrics(self.labels[subset], scores[subset], threshold)
            result.update(
                benign_domains=len(set(self.domains[subset & (self.labels == 0)])),
                phishing_domains=len(set(self.domains[subset & (self.labels == 1)])),
            )
            strata[name] = result
        checks = [passed for gate in gates.values() for passed in gate.values()]
        balance_ok = (
            overall["balanced_accuracy"] is not None
            and overall["balanced_accuracy"] >= self.goal["balanced_accuracy_minimum"]
        )
        return {
            "threshold": threshold, "overall": overall, "sources": results, "strata": strata,
            "source_gates": gates, "balanced_accuracy_gate": balance_ok,
            "gate_pass": balance_ok and bool(checks) and all(checks),
        }


def batch_indices(indices):
    for start in range(0, indices.size, BATCH):
        yield indices[start:start + BATCH]


def lexical_text(url):
    parts = urlsplit(url)
    host = PORT_PATTERN.sub("", parts.netloc).removeprefix("www.")
    query_keys = "&".join(field.partition("=")[0] for field in parts.query.split("&") if field)
    return DIGIT_RUN.sub("0", f"{host}{parts.path}?{query_keys}".lower())


def vectorizer():
    return HashingVectorizer(
        analyzer="char", ngram_range=(3, 5), n_features=2 ** 18, alternate_sign=False,
        binary=True, norm="l2", dtype=np.float64, lowercase=False,
    )


def lexical_input(vector, urls, indices):
    if isinstance(vector, tuple):
        components = [lexical_components(urls[index]) for index in indices]
        return hstack(
            [view.transform(values) * weight
             for (view, weight), values in zip(vector, zip(*components))],
            format="csr",
        )
    return vector.transform(lexical_text(urls[index]) for index in indices)


def fit_lexical(data, seed, vector=None, sample_weight=None, epochs=5, alpha=0.00001):
    if vector is None:
        vector = vectorizer()
    model = SGDClassifier(loss="log_loss", alpha=alpha, average=True, random_state=seed)
    train = data.roles["train"]
    generator = np.random.default_rng(seed)
    for epoch in range(epochs):
        for batch in batch_indices(generator.permutation(train)):
            weights = sample_weight[batch] if sample_weight is not None else None
            model.partial_fit(
                lexical_input(vector, data.urls, batch), data.labels[batch],
                classes=[0, 1], sample_weight=weights,
            )
        print(f"Sparse lexical training epoch {epoch + 1}/{epochs} complete.", flush=True)
    return vector, model


def lexical_scores(vector, model, urls, indices):
    return np.concatenate([
        model.predict_proba(lexical_input(vector, urls, batch))[:, 1]
        for batch in batch_indices(indices)
    ])


def candidate_rank(result, goal):
    per_source = result["sources"]
    worst_recall = min(per_source[name]["phishing_recall"] for name, gates in result["source_gates"].items()
                       if "phishing" in gates)
    worst_fpr = max(per_source[name]["benign_escalation"] for name, gates in result["source_gates"].items()
                    if "benign" in gates)
    return (
        result["gate_pass"], worst_fpr <= goal["benign_escalation_maximum"],
        worst_recall, result["overall"]["balanced_accuracy"], -worst_fpr,
    )


def load_protocol(revision):
    protocol = json.loads((ROOT / "protocol.json").read_text(encoding="utf-8"))
    dataset, census_path = dataset_paths(revision)
    census = json.loads(census_path.read_text(encoding="utf-8"))
    if checksum(dataset) != census["corpus_sha256"]:
        raise ValueError("Development data differ from the audited census")
    if checksum(ROOT / "protocol.json") != census["protocol_sha256"]:
        raise ValueError("Protocol differs from the data preparation record")
    return protocol, census, dataset


def run(name):
    protocol, census, dataset = load_protocol("initial")
    ARTIFACTS.mkdir(parents=True, exist_ok=True)
    goal, seed = protocol["goal"], protocol["seed"]
    data = load_data(dataset)
    fit, calibration, decision = (data.roles[role] for role in ("train", "calibration", "decision"))
    calibrator = Evaluation(data, calibration, goal)
    evaluator = Evaluation(data, decision, goal)
    fitted = {}
    scores = {}
    results = {}

    def measure(candidate, probabilities):
        threshold, limits = calibrator.calibrate(probabilities[0], goal["benign_escalation_maximum"])
        results[candidate] = {
            "calibration_source_cutoffs": limits,
            "calibration": calibrator.evaluate(probabilities[0], threshold),
            "decision": evaluator.evaluate(probabilities[1], threshold),
            "decision_at_0_5": metrics(evaluator.labels, probabilities[1], 0.5),
        }
        decision_result = results[candidate]["decision"]
        overall = decision_result["overall"]
        print(
            f"{candidate}: threshold={threshold:.6f}, balanced={overall['balanced_accuracy']:.2%}, "
            f"recall={overall['phishing_recall']:.2%}, benign escalation={overall['benign_escalation']:.2%}, "
            f"gate={decision_result['gate_pass']}", flush=True,
        )

    v4_path = ML / "artifacts" / "phishsense_url_v4.joblib"
    v4 = joblib.load(v4_path)
    v4_indices = v4["retained_v3_indices"]
    v4_probabilities = v4["model"].predict_proba(data.features[decision][:, v4_indices])[:, 1]
    baseline = evaluator.evaluate(v4_probabilities, 0.1629)
    print(f"Frozen V4 on these decision rows: {baseline['overall']['balanced_accuracy']:.2%} balanced.", flush=True)
    models = {
        "structured_logistic": make_pipeline(StandardScaler(), LogisticRegression(max_iter=600, random_state=seed)),
        "structured_boost": HistGradientBoostingClassifier(
            max_iter=160, max_leaf_nodes=31, learning_rate=0.10, min_samples_leaf=35,
            l2_regularization=1, early_stopping=False, random_state=seed,
        ),
    }
    for candidate, model in models.items():
        print(f"Fitting {candidate} on {fit.size:,} URLs.", flush=True)
        model.fit(data.features[fit], data.labels[fit])
        fitted[candidate] = model
        scores[candidate] = tuple(model.predict_proba(data.features[group])[:, 1] for group in (calibration, decision))
        measure(candidate, scores[candidate])

    vector, lexical = fit_lexical(data, seed)
    scores["sparse_lexical"] = tuple(lexical_scores(vector, lexical, data.urls, group) for group in (calibration, decision))
    measure("sparse_lexical", scores["sparse_lexical"])
    for lexical_weight in (0.25, 0.5, 0.75):
        candidate = f"blend_lexical_{int(lexical_weight * 100)}"
        scores[candidate] = tuple(
            (1 - lexical_weight) * structure + lexical_weight * spelling
            for structure, spelling in zip(scores["structured_boost"], scores["sparse_lexical"])
        )
        measure(candidate, scores[candidate])

    selected = max(results, key=lambda candidate: candidate_rank(results[candidate]["decision"], goal))
    threshold = results[selected]["decision"]["threshold"]
    lexical_weight = 0.0
    structure_model = fitted.get(selected)
    if selected == "sparse_lexical":
        lexical_weight = 1.0
    elif selected.startswith("blend_"):
        lexical_weight = int(selected.rsplit("_", maxsplit=1)[1]) / 100
        structure_model = fitted["structured_boost"]
    path = ARTIFACTS / f"{name}.joblib"
    temporary = path.with_suffix(".part")
    joblib.dump({
        "candidate": selected, "threshold": threshold, "structure_model": structure_model,
        "feature_order": FEATURE_NAMES, "feature_set": "frozen_v3", "lexical_weight": lexical_weight,
        "vectorizer": vector if lexical_weight else None, "lexical_model": lexical if lexical_weight else None,
        "corpus_sha256": census["corpus_sha256"], "protocol_sha256": census["protocol_sha256"],
        "deployment_approved": False,
    }, temporary, compress=3)
    temporary.replace(path)
    report = {
        "run": name, "developed_on": census["corpus_sha256"], "goal": goal,
        "frozen_v4_artifact_sha256": checksum(v4_path),
        "frozen_v4_on_v5_decision": baseline, "candidates": results, "selected": selected,
        "selected_artifact_sha256": checksum(path), "sealed_confirmation_opened": False,
    }
    save_json(REPORTS / f"{name}.json", report)
    print(f"Selected {selected}. Research artifact and metrics saved.", flush=True)


def predict_bundle(bundle, urls, structure=None):
    if not urls:
        return np.array([], dtype=np.float64)
    urls = [normalize(url)[2] for url in urls]
    weight = bundle["lexical_weight"]
    scores = np.zeros(len(urls), dtype=np.float64)
    if weight < 1:
        if structure is None:
            features = expanded_features if bundle["feature_set"] == "expanded" else extract_features
            structure = np.array([features(url) for url in urls], dtype=np.float32)
        scores += (1 - weight) * bundle["structure_model"].predict_proba(structure)[:, 1]
    if weight > 0:
        scores += weight * lexical_scores(bundle["vectorizer"], bundle["lexical_model"], urls, np.arange(len(urls)))
    return scores


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--name", default="v5_initial")
    run(parser.parse_args().name)

"""Compare a focused deep-link classifier and frozen V5 on identical fresh domains."""

import argparse
from array import array
import csv
import time

from v6_data import CSV, REPORTS, ROOT, checksum, read_json, write_json
from v6_model import DeepLinkClassifier, FrozenV5, encode_inputs, np, probabilities, torch

from signals import EXPANDED_NAMES, expanded_features
from train import Data, Evaluation
from train_cnn import training_loss
from train_expanded import source_weights


BATCH = 384
CAPS = (0.09, 0.10)
BLEND_WEIGHTS = (0.25, 0.50, 0.75, 1.00)


def load_corpus(include_train=True):
    audit = read_json(REPORTS / "data_census.json")
    if checksum(CSV) != audit["corpus_sha256"] or checksum(ROOT / "protocol.json") != audit["protocol_sha256"]:
        raise ValueError("The V6 dataset or protocol differs from the preparation record")
    urls, labels, sources, domains, deep, query = [], [], [], [], [], []
    feature_rows = array("f")
    roles = {"train": [], "calibration": [], "decision": []}
    with CSV.open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            if row["role"] == "train" and (not include_train or row["deep"] != "1"):
                continue
            roles[row["role"]].append(len(urls))
            urls.append(row["url"])
            labels.append(int(row["label"]))
            sources.append(row["source"])
            domains.append(row["domain"])
            deep.append(row["deep"] == "1")
            query.append(row["query"] == "1")
            feature_rows.extend(expanded_features(row["url"]))
            if len(urls) % 40000 == 0:
                print(f"Prepared V6 structure for {len(urls):,} URLs.", flush=True)
    return Data(
        urls, np.asarray(labels, dtype=np.int8), np.asarray(sources, dtype=object),
        np.asarray(domains, dtype=object), np.asarray(deep), np.asarray(query),
        {role: np.asarray(indices, dtype=np.int64) for role, indices in roles.items()},
        np.frombuffer(feature_rows, dtype=np.float32).reshape(-1, len(EXPANDED_NAMES)),
    )


class Cohort:
    def __init__(self, data, role, goal):
        self.rows = data.roles[role]
        self.deep = data.deep[self.rows]
        self.all_urls = Evaluation(data, self.rows, goal)
        self.deep_urls = Evaluation(data, self.rows[self.deep], goal)

    def cutoff(self, scores, cap):
        deep_scores = scores[self.deep]
        threshold, by_source = self.deep_urls.calibrate(deep_scores, cap)
        benign = np.sort(deep_scores[self.deep_urls.labels == 0])[::-1]
        aggregate_bound = float(np.nextafter(benign[int(len(benign) * cap)], np.inf))
        return max(threshold, aggregate_bound), by_source

    def evaluate(self, v5_scores, v5_threshold, candidate_scores, deep_threshold):
        margins = np.where(self.deep, candidate_scores - deep_threshold, v5_scores - v5_threshold)
        return {
            "all_urls": self.all_urls.evaluate(margins, 0),
            "deep_urls": self.deep_urls.evaluate(margins[self.deep], 0),
        }


def has_benign_cap(result, cap):
    return (result["overall"]["benign_escalation"] <= cap
            and all(gate.get("benign", True) for gate in result["source_gates"].values()))


def rank(result, goal):
    deep = result["deep_urls"]
    total = result["all_urls"]
    target_cap = goal["benign_escalation_maximum"]
    eligible = has_benign_cap(deep, target_cap) and has_benign_cap(total, target_cap)
    recall = deep["overall"]["phishing_recall"]
    worst_recall = min(
        deep["sources"][label]["phishing_recall"]
        for label, gates in deep["source_gates"].items() if "phishing" in gates
    )
    target = (eligible and recall >= goal["phishing_recall_minimum"]
              and worst_recall >= goal["phishing_recall_minimum"])
    return target, eligible, recall, worst_recall, -deep["overall"]["benign_escalation"]


def fit(data, inputs, calibration, indices, device, use_query, epochs, goal, seed):
    torch.manual_seed(seed)
    model = DeepLinkClassifier(use_query).to(device)
    label = torch.from_numpy(data.labels.astype(np.float32)).to(device)
    weight = torch.from_numpy(source_weights(data).astype(np.float32)).to(device)
    training = indices["train"]
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.0014, weight_decay=0.01, fused=device.type == "cuda")
    steps = (training.numel() + BATCH - 1) // BATCH
    schedule = torch.optim.lr_scheduler.OneCycleLR(optimizer, max_lr=0.002, epochs=epochs, steps_per_epoch=steps)
    use_amp = device.type == "cuda"
    scaler = torch.amp.GradScaler(device.type, enabled=use_amp)
    best, best_epoch, state = None, 0, None
    history = []
    for epoch in range(1, epochs + 1):
        model.train()
        loss_sum = torch.zeros((), device=device)
        order = training[torch.randperm(training.numel(), device=device)]
        for batch in order.split(BATCH):
            optimizer.zero_grad(set_to_none=True)
            with torch.autocast(device.type, dtype=torch.float16, enabled=use_amp):
                logits = model(*(values[batch] for values in inputs))
                loss = training_loss(logits, label[batch], weight[batch], "hard-negative-ranking")
            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()
            schedule.step()
            loss_sum += loss.detach()
        scores = probabilities(model, inputs, indices["calibration"])
        cutoff, _ = calibration.cutoff(scores, 0.09)
        result = calibration.deep_urls.evaluate(scores[calibration.deep], cutoff)
        overall = result["overall"]
        recall = overall["phishing_recall"]
        benign = overall["benign_escalation"]
        quality = (has_benign_cap(result, goal["benign_escalation_maximum"]), recall, -benign)
        if best is None or quality > best:
            best, best_epoch = quality, epoch
            state = {name: part.detach().cpu().clone() for name, part in model.state_dict().items()}
        history.append(dict(epoch=epoch, train_loss=(loss_sum / steps).item(), deep_recall=recall, deep_benign_escalation=benign))
        print(f"V6 epoch {epoch}/{epochs}: calibration deep recall {recall:.2%}, benign escalation {benign:.2%}.", flush=True)
    model.load_state_dict(state)
    return model, best_epoch, history


def run(device, epochs):
    started = time.monotonic()
    protocol = read_json(ROOT / "protocol.json")
    target, seed = protocol["targets"], protocol["seed"]
    goal = {
        "minimum_domains_for_source_gate": target["minimum_supported_domains_per_class"],
        "balanced_accuracy_minimum": 0.90,
        "phishing_recall_minimum": target["deep_phishing_recall"],
        "benign_escalation_maximum": target["maximum_benign_escalation"],
    }
    data = load_corpus()
    train = data.roles["train"]
    names = ("calibration", "decision")
    calibration, decision = cohorts = [Cohort(data, role, goal) for role in names]
    frozen = FrozenV5(device)
    paired_baseline = tuple(
        frozen.score([data.urls[index] for index in group.rows], data.features[group.rows])
        for group in cohorts
    )
    results = {}

    def measure(name, scores, cutoff, by_source=None, weight=0.0):
        measurements = {
            role: group.evaluate(v5, frozen.threshold, score, cutoff)
            for role, group, v5, score in zip(names, cohorts, paired_baseline, scores)
        }
        measurements.update(
            deep_cutoff=cutoff, calibration_source_cutoffs=by_source, specialist_weight=weight,
            decision_rank=list(rank(measurements["decision"], goal)),
        )
        results[name] = measurements
        deep = measurements["decision"]["deep_urls"]["overall"]
        overall = measurements["decision"]["all_urls"]["overall"]
        print(f"{name}: decision deep recall={deep['phishing_recall']:.2%}, "
              f"deep benign escalation={deep['benign_escalation']:.2%}, "
              f"overall benign escalation={overall['benign_escalation']:.2%}.", flush=True)

    measure("v5_frozen", paired_baseline, frozen.threshold)
    for cap in CAPS:
        cutoff, per_source = calibration.cutoff(paired_baseline[0], cap)
        measure(f"v5_deep_cutoff@{cap:.0%}", paired_baseline, cutoff, per_source)
    write_json(REPORTS / "cutoff_baseline.json", results)

    benign_query_domains = len(set(data.domains[train[(data.labels[train] == 0) & data.query[train]]]))
    use_query = benign_query_domains >= target["minimum_supported_domains_per_class"]
    print(f"Training the path specialist on {train.size:,} deep links. "
          f"Benign query domains {benign_query_domains:,}. Query-key branch enabled={use_query}.", flush=True)
    training_features = data.features[train]
    mean = training_features.mean(axis=0)
    std = np.maximum(training_features.std(axis=0), 0.05)
    del training_features
    inputs = encode_inputs(data, mean, std, use_query, device)
    indices = {role: torch.from_numpy(rows).to(device) for role, rows in data.roles.items()}
    model, epoch, history = fit(data, inputs, calibration, indices, device, use_query, epochs, goal, seed)
    specialist = tuple(probabilities(model, inputs, indices[role]) for role in names)
    for weight in BLEND_WEIGHTS:
        blended = tuple(weight * window + (1 - weight) * v5 for window, v5 in zip(specialist, paired_baseline))
        for cap in CAPS:
            cutoff, per_source = calibration.cutoff(blended[0], cap)
            measure(f"window_{weight:.0%}@{cap:.0%}", blended, cutoff, per_source, weight)

    selected = max(results, key=lambda name: results[name]["decision_rank"])
    neural_names = [name for name, result in results.items() if result["specialist_weight"]]
    best_neural = max(neural_names, key=lambda name: results[name]["decision_rank"])
    model_dir = ROOT / "artifacts" / "local"
    model_dir.mkdir(parents=True, exist_ok=True)
    artifact = model_dir / "v6_deep_link_specialist.pt"
    pending = artifact.with_suffix(".part")
    torch.save({
        "state": {key: value.detach().cpu() for key, value in model.state_dict().items()},
        "mean": torch.from_numpy(mean), "std": torch.from_numpy(std), "use_query_keys": use_query,
        "active_candidate": selected, "best_window_candidate": best_neural,
        "selected_deep_cutoff": results[selected]["deep_cutoff"],
        "selected_window_weight": results[selected]["specialist_weight"],
        "best_window_deep_cutoff": results[best_neural]["deep_cutoff"],
        "best_window_weight": results[best_neural]["specialist_weight"],
        "v5_threshold": frozen.threshold, "v5_sha256": frozen.report["selected_artifact_sha256"],
        "corpus_sha256": checksum(CSV), "deployment_approved": False,
    }, pending)
    pending.replace(artifact)
    reloaded = torch.load(artifact, map_location=device, weights_only=True)
    model.load_state_dict(reloaded["state"])
    second_pass = probabilities(model, inputs, indices["decision"])
    replay_weight = results[best_neural]["specialist_weight"]
    replay_combination = replay_weight * second_pass + (1 - replay_weight) * paired_baseline[1]
    replay_values = decision.evaluate(paired_baseline[1], frozen.threshold, replay_combination, results[best_neural]["deep_cutoff"])
    expected = results[best_neural]["decision"]["all_urls"]["overall"]
    observed = replay_values["all_urls"]["overall"]
    if any(expected[key] != observed[key] for key in ("tp", "tn", "fp", "fn")):
        raise ValueError("Reloaded specialist did not reproduce the stored decision counts")

    write_json(REPORTS / "development_results.json", {
        "protocol_sha256": checksum(ROOT / "protocol.json"), "corpus_sha256": checksum(CSV),
        "artifact_sha256": checksum(artifact), "selected": selected, "best_path_specialist": best_neural,
        "candidates": results, "used_query_keys": use_query, "benign_training_query_domains": benign_query_domains,
        "selected_training_epoch": epoch, "epoch_history_calibration": history,
        "calibration_urls": int(calibration.rows.size), "fresh_decision_urls": int(decision.rows.size),
        "training_deep_url_count": int(train.size), "verified_artifact_replay": True,
        "prior_blind_scores_used": False, "device": str(device), "wall_seconds": round(time.monotonic() - started, 1),
    })
    print(f"Selected {selected}. Reloaded specialist reproduced its decision results.", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--epochs", type=int, default=8)
    parser.add_argument("--device", choices=("cuda", "cpu"), default="cuda")
    args = parser.parse_args()
    if args.device == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA unavailable in the research environment")
    torch.set_num_threads(2)
    torch.set_float32_matmul_precision("high")
    run(torch.device(args.device), args.epochs)

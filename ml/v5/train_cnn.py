"""Train a character CNN and compare it with the linear V5 model on the same rows."""

import argparse
import json
import re
import sys
import time
from urllib.parse import urlsplit

from prepare import ROOT

sys.path.insert(0, str(ROOT / ".torchdeps"))

import joblib
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

from ml.src.features_v3 import extract_features
from signals import EXPANDED_NAMES, expanded_features
from train import (
    ARTIFACTS, ML, REPORTS, Evaluation, candidate_rank, checksum, load_data,
    load_protocol, metrics, predict_bundle, save_json,
)
from train_expanded import measure, source_weights


HOST_WIDTH, PATH_WIDTH = 112, 176
BOS, EOS, NON_ASCII = 128, 129, 130
BATCH = 512
DIGITS = re.compile(rb"[0-9]")


def sequence(component, width):
    data = DIGITS.sub(b"0", component.lower().encode("ascii", errors="replace"))
    interior = width - 2
    if len(data) > interior:
        front = interior // 2
        data = data[:front] + data[-(interior - front):]
    return bytes([BOS]) + data.replace(b"?", bytes([NON_ASCII])) + bytes([EOS])


def encode(urls):
    hosts = np.zeros((len(urls), HOST_WIDTH), dtype=np.uint8)
    paths = np.zeros((len(urls), PATH_WIDTH), dtype=np.uint8)
    for index, url in enumerate(urls):
        parts = urlsplit(url)
        host = sequence(parts.hostname, HOST_WIDTH)
        path = sequence(parts.path, PATH_WIDTH)
        hosts[index, :len(host)] = np.frombuffer(host, np.uint8)
        paths[index, :len(path)] = np.frombuffer(path, np.uint8)
    return hosts, paths


class CharacterEncoder(nn.Module):
    def __init__(self):
        super().__init__()
        self.embedding = nn.Embedding(NON_ASCII + 1, 24, padding_idx=0)
        self.first = nn.Conv1d(24, 48, 5, padding=2)
        self.second = nn.Conv1d(48, 48, 5, padding=4, dilation=2)
        self.norm = nn.BatchNorm1d(48)

    def forward(self, tokens):
        mask = tokens.ne(0).unsqueeze(1)
        states = self.embedding(tokens.long()).transpose(1, 2)
        states = F.gelu(self.first(states)) * mask
        states = F.gelu(self.norm(self.second(states)) + states)
        maximum = states.masked_fill(~mask, -torch.inf).amax(dim=-1)
        average = (states * mask).sum(dim=-1) / mask.sum(dim=-1)
        return torch.cat((maximum, average), dim=-1)


class URLCNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.host = CharacterEncoder()
        self.path = CharacterEncoder()
        self.structure = nn.Sequential(nn.Linear(len(EXPANDED_NAMES), 48), nn.GELU())
        self.output = nn.Sequential(
            nn.Linear(240, 96), nn.LayerNorm(96), nn.GELU(), nn.Dropout(0.22),
            nn.Linear(96, 24), nn.GELU(), nn.Linear(24, 1),
        )

    def forward(self, hosts, paths, structure):
        combined = torch.cat((self.host(hosts), self.path(paths), self.structure(structure)), dim=-1)
        return self.output(combined).squeeze(-1)


def tensor_inputs(data, mean, std, device):
    hosts, paths = encode(data.urls)
    structure = np.clip((data.features - mean) / std, -20, 20)
    return tuple(torch.from_numpy(array).to(device) for array in (hosts, paths, structure))


def probabilities(model, inputs, indices):
    model.eval()
    all_probabilities = []
    with torch.inference_mode():
        for batch in indices.split(BATCH):
            scores = model(*(value[batch] for value in inputs)).sigmoid()
            all_probabilities.append(scores.cpu().numpy().astype(np.float64))
    return np.concatenate(all_probabilities)


def training_loss(logits, labels, weights, objective):
    loss = F.binary_cross_entropy_with_logits(logits, labels, weight=weights)
    if objective == "binary":
        return loss
    positive = labels == 1
    positives, negatives = logits[positive].float(), logits[~positive].float()
    if not positives.numel() or not negatives.numel():
        return loss
    hardest = negatives.topk(max(1, negatives.numel() // 10)).values
    separation = F.softplus(hardest[None, :] - positives[:, None])
    return 0.65 * loss + 0.35 * (separation.mean(dim=1) * weights[positive]).mean()


def fit(data, indices, inputs, calibration, goal, seed, epochs, device, objective):
    torch.manual_seed(seed)
    train = indices["train"]
    labels = torch.from_numpy(data.labels.astype(np.float32)).to(device)
    weights = torch.from_numpy(source_weights(data).astype(np.float32)).to(device)
    model = URLCNN().to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.0014, weight_decay=0.01, fused=(device.type == "cuda"))
    steps = (train.numel() + BATCH - 1) // BATCH
    scheduler = torch.optim.lr_scheduler.OneCycleLR(optimizer, max_lr=0.0025, epochs=epochs, steps_per_epoch=steps)
    use_amp = device.type == "cuda"
    scaler = torch.amp.GradScaler(device.type, enabled=use_amp)
    best_rank, best_state, best_epoch = None, None, 0
    history = []
    for epoch in range(1, epochs + 1):
        model.train()
        loss_sum = torch.zeros((), device=device)
        epoch_order = train[torch.randperm(train.numel(), device=device)]
        for batch in epoch_order.split(BATCH):
            optimizer.zero_grad(set_to_none=True)
            with torch.autocast(device.type, dtype=torch.float16, enabled=use_amp):
                logits = model(*(value[batch] for value in inputs))
                loss = training_loss(logits, labels[batch], weights[batch], objective)
            scaler.scale(loss).backward()
            scaler.step(optimizer)
            scaler.update()
            scheduler.step()
            loss_sum += loss.detach()
        scores = probabilities(model, inputs, indices["calibration"])
        threshold, _ = calibration.calibrate(scores, 0.09)
        result = calibration.evaluate(scores, threshold)
        rank = candidate_rank(result, goal)
        history.append({
            "epoch": epoch, "loss": (loss_sum / steps).item(), "calibration_balanced": rank[3],
            "calibration_worst_source_recall": rank[2],
        })
        if best_rank is None or rank > best_rank:
            best_rank, best_epoch = rank, epoch
            best_state = {name: weight.detach().cpu().clone() for name, weight in model.state_dict().items()}
        print(
            f"Epoch {epoch}/{epochs}: loss {history[-1]['loss']:.4f}, "
            f"calibration balanced {rank[3]:.2%}, lowest source recall {rank[2]:.2%}.",
            flush=True,
        )
    model.load_state_dict(best_state)
    return model, best_state, best_epoch, history


def linear_probabilities(data, group_names, bundle):
    return tuple(
        predict_bundle(bundle, [data.urls[index] for index in data.roles[role]], data.features[data.roles[role]])
        for role in group_names
    )


def depth_cutoffs(evaluator, scores, cap):
    roots = evaluator.strata["root"]
    fallback, _ = evaluator.calibrate(scores, cap)
    quantiles = np.linspace(0, 1, 129)
    grids = [
        np.unique(np.r_[-1, np.quantile(scores[stratum], quantiles), fallback, 2])
        for stratum in (roots, ~roots)
    ]

    def escalated(subset):
        root_scores = np.sort(scores[subset & roots])
        deep_scores = np.sort(scores[subset & ~roots])
        root_count = root_scores.size - np.searchsorted(root_scores, grids[0], side="left")
        deep_count = deep_scores.size - np.searchsorted(deep_scores, grids[1], side="left")
        return root_count[:, None] + deep_count[None, :]

    minimum = evaluator.goal["minimum_domains_for_source_gate"]
    positive = evaluator.labels == 1
    shape = (grids[0].size, grids[1].size)
    available = np.ones(shape, dtype=bool)
    worst_recall = np.ones(shape, dtype=float)
    for subset, negatives, positives in evaluator.sources.values():
        if negatives >= minimum:
            selection = subset & ~positive
            available &= escalated(selection) <= int(selection.sum() * cap)
        if positives >= minimum:
            selection = subset & positive
            worst_recall = np.minimum(worst_recall, escalated(selection) / selection.sum())
    balanced = (escalated(positive) / positive.sum() + 1 - escalated(~positive) / (~positive).sum()) / 2
    rows, columns = np.nonzero(available)
    rank = np.lexsort((balanced[available], worst_recall[available]))[-1]
    return [float(grids[0][rows[rank]]), float(grids[1][columns[rank]])]


def adjust_for_depth(scores, evaluator, cutoffs):
    if cutoffs is None:
        return scores
    return scores - np.where(evaluator.strata["root"], cutoffs[0], cutoffs[1])


def run(revision, epochs, name, device, objective):
    protocol, census, corpus = load_protocol(revision)
    started = time.monotonic()
    goal, seed = protocol["goal"], protocol["seed"]
    print(f"Character CNN on {device} with {objective} objective. Encoding host and path features.", flush=True)
    data = load_data(corpus, expanded_features, len(EXPANDED_NAMES))
    training = data.features[data.roles["train"]]
    mean = training.mean(axis=0)
    std = np.maximum(training.std(axis=0), 0.05)
    del training
    inputs = tensor_inputs(data, mean, std, device)
    roles = {role: torch.from_numpy(index).to(device) for role, index in data.roles.items()}
    names = ("calibration", "decision")
    calibrator, evaluator = [Evaluation(data, data.roles[role], goal) for role in names]
    model, state, best_epoch, history = fit(data, roles, inputs, calibrator, goal, seed, epochs, device, objective)
    cnn_scores = tuple(probabilities(model, inputs, roles[role]) for role in names)

    v4_path = ML / "artifacts" / "phishsense_url_v4.joblib"
    legacy = joblib.load(v4_path)
    v4_matrix = np.asarray([extract_features(data.urls[i]) for i in data.roles["decision"]], dtype=np.float32)
    v4_scores = legacy["model"].predict_proba(v4_matrix[:, legacy["retained_v3_indices"]])[:, 1]
    v4_result = evaluator.evaluate(v4_scores, 0.1629)

    linear_path = ARTIFACTS / "v5_expanded.joblib"
    linear = joblib.load(linear_path)
    sparse_scores = linear_probabilities(data, names, linear)
    reference = evaluator.evaluate(sparse_scores[1], linear["threshold"])
    results = {}
    candidate_weights = {}
    candidate_scores = {}
    candidate_depth = {}
    for weight in (1.0, 0.70, 0.50, 0.30):
        blended = tuple(weight * one + (1 - weight) * two for one, two in zip(cnn_scores, sparse_scores))
        for cap, separate_depth in ((0.10, False), (0.09, False), (0.09, True)):
            mode = "_depth" if separate_depth else ""
            candidate = f"cnn_{int(weight * 100)}{mode}@{int(cap * 100)}"
            cutoffs = depth_cutoffs(calibrator, blended[0], cap) if separate_depth else None
            adjusted = tuple(adjust_for_depth(score, group, cutoffs) for score, group in zip(blended, (calibrator, evaluator)))
            if separate_depth:
                decision = evaluator.evaluate(adjusted[1], 0)
                measured = {
                    "calibration_cap": cap, "root_deep_cutoffs": cutoffs,
                    "calibration": calibrator.evaluate(adjusted[0], 0),
                    "decision": decision,
                    "decision_at_0_5": metrics(evaluator.labels, blended[1], 0.5),
                    "decision_rank": list(candidate_rank(decision, goal)),
                }
            else:
                measured = measure(calibrator, evaluator, blended, cap, goal)
            results[candidate] = measured
            candidate_weights[candidate] = weight
            candidate_scores[candidate] = adjusted
            candidate_depth[candidate] = cutoffs
            outcome = measured["decision"]["overall"]
            print(
                f"{candidate}: accuracy={outcome['accuracy']:.2%}, balanced={outcome['balanced_accuracy']:.2%}, "
                f"recall={outcome['phishing_recall']:.2%}, benign escalation={outcome['benign_escalation']:.2%}.",
                flush=True,
            )
    selected = max(results, key=lambda candidate: results[candidate]["decision_rank"])
    use_linear = candidate_weights[selected] < 1
    path = ARTIFACTS / f"{name}.pt"
    temporary = path.with_suffix(".part")
    torch.save({
        "candidate": selected, "state": state, "mean": torch.from_numpy(mean.copy()), "std": torch.from_numpy(std.copy()),
        "cnn_weight": candidate_weights[selected], "linear_artifact_sha256": checksum(linear_path) if use_linear else "",
        "root_deep_cutoffs": candidate_depth[selected],
        "threshold": results[selected]["decision"]["threshold"], "deployment_approved": False,
    }, temporary)
    temporary.replace(path)
    reloaded = torch.load(path, map_location=device, weights_only=True)
    model.load_state_dict(reloaded["state"])
    replay = probabilities(model, inputs, roles["decision"])
    weight = reloaded["cnn_weight"]
    replay = weight * replay + (1 - weight) * sparse_scores[1]
    replay = adjust_for_depth(replay, evaluator, reloaded["root_deep_cutoffs"])
    operation = evaluator.evaluate(replay, reloaded["threshold"])
    expected = results[selected]["decision"]["overall"]
    counts = ("tp", "fp", "tn", "fn")
    if any(operation["overall"][key] != expected[key] for key in counts):
        raise RuntimeError("Reloading the character CNN changed a confusion-matrix count")
    calibration_scores, decision_scores = candidate_scores[selected]
    recall_threshold, source_cutoffs = calibrator.recall_cutoff(
        calibration_scores, goal["phishing_recall_minimum"],
    )

    report = {
        "run": name, "revision": revision, "developed_on": census["corpus_sha256"], "goal": goal,
        "training_objective": objective,
        "epoch_selected_on_calibration_only": best_epoch, "epochs": history,
        "frozen_v4_artifact_sha256": checksum(v4_path), "frozen_v4_on_v5_decision": v4_result,
        "expanded_v5_on_same_decision": reference, "candidates": results, "selected": selected,
        "selected_artifact_sha256": checksum(path), "linear_artifact_sha256": checksum(linear_path),
        "saved_artifact_counts_reproduced": True, "sealed_confirmation_opened": False,
        "diagnostic_cutoff_for_minimum_source_recall": {
            "threshold": recall_threshold, "calibration_source_cutoffs": source_cutoffs,
            "calibration": calibrator.evaluate(calibration_scores, recall_threshold),
            "decision": evaluator.evaluate(decision_scores, recall_threshold),
        },
        "device": str(device), "torch_version": str(torch.__version__),
        "wall_seconds": round(time.monotonic() - started, 1),
    }
    save_json(REPORTS / f"{name}.json", report)
    print(f"Selected {selected}. Reloaded model reproduced the reported confusion matrix.", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revision", choices=["expanded", "enriched"], default="enriched")
    parser.add_argument("--epochs", type=int, default=9)
    parser.add_argument("--name", default="v5_cnn")
    parser.add_argument("--device", choices=["cuda", "cpu"], default="cuda")
    parser.add_argument("--objective", choices=["binary", "hard-negative-ranking"], default="binary")
    args = parser.parse_args()
    if args.device == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA is unavailable in this research environment")
    torch.set_num_threads(2)
    torch.set_float32_matmul_precision("high")
    run(args.revision, args.epochs, args.name, torch.device(args.device), args.objective)

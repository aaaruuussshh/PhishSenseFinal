"""Allocate the review budget across roots and deep links using calibration only."""

from v6_data import CSV, REPORTS, ROOT, checksum, read_json, write_json
from v6_model import DeepLinkClassifier, FrozenV5, encode_inputs, np, probabilities, torch
from v6_train import Cohort, load_corpus, rank


CALIBRATION_CAPS = (0.085, 0.09, 0.095, 0.10)
WEIGHTS = (0.0, 0.25, 0.50, 0.75, 1.0)


def negative_groups(evaluation, minimum):
    benign = evaluation.labels == 0
    yield benign
    for subset, count, _ in evaluation.sources.values():
        if count >= minimum:
            yield benign & subset


def cutoff_for_budget(descending, budget):
    if budget >= len(descending):
        return 0.0
    return float(np.nextafter(descending[budget], np.inf))


def calibrated_cutoffs(cohort, v5_scores, v5_cutoff, deep_scores, cap, keep_root, minimum):
    deep = cohort.deep
    labels = cohort.all_urls.labels
    deep_constraints = [
        (np.sort(deep_scores[deep][mask])[::-1], int(np.count_nonzero(mask) * cap))
        for mask in negative_groups(cohort.deep_urls, minimum)
    ]
    deep_only_cutoff = max(cutoff_for_budget(values, allowed) for values, allowed in deep_constraints)
    full_constraints = [
        (np.sort(v5_scores[mask & ~deep]), np.sort(deep_scores[mask & deep])[::-1],
         int(np.count_nonzero(mask) * cap))
        for mask in negative_groups(cohort.all_urls, minimum)
    ]
    baseline_tp = np.count_nonzero((v5_scores >= v5_cutoff) & (labels == 1))
    root_cutoffs = [v5_cutoff]
    if not keep_root:
        root_cutoffs.extend(np.quantile(v5_scores[~deep], np.linspace(0, 1, 201)))
    chosen, score = None, None
    for root_cutoff in sorted(set(root_cutoffs)):
        if root_cutoff < v5_cutoff:
            continue
        budgets = [
            (values, allowed - (len(roots) - np.searchsorted(roots, root_cutoff, side="left")))
            for roots, values, allowed in full_constraints
        ]
        if any(allowed < 0 for _, allowed in budgets):
            continue
        needed = max([deep_only_cutoff] + [cutoff_for_budget(values, allowed) for values, allowed in budgets])
        escalated = np.where(deep, deep_scores >= needed, v5_scores >= root_cutoff)
        total_tp = np.count_nonzero(escalated & (labels == 1))
        deep_tp = np.count_nonzero(escalated & (labels == 1) & deep)
        total_fp = np.count_nonzero(escalated & (labels == 0))
        quality = total_tp >= baseline_tp, deep_tp, total_tp, -total_fp, -root_cutoff
        if score is None or quality > score:
            score, chosen = quality, (float(root_cutoff), needed)
    return chosen


def paired_changes(data, decision, original, candidate):
    labels = decision.all_urls.labels
    pairs = {}
    for name, group in (
        ("all", np.ones(len(labels), dtype=bool)), ("root", ~decision.deep), ("deep", decision.deep),
        ("query", data.query[decision.rows]),
    ):
        positive, negative = group & (labels == 1), group & (labels == 0)
        pairs[name] = {
            "phishing_rescued": int(np.count_nonzero(positive & ~original & candidate)),
            "phishing_regressions": int(np.count_nonzero(positive & original & ~candidate)),
            "benign_new_escalations": int(np.count_nonzero(negative & ~original & candidate)),
            "benign_escalations_removed": int(np.count_nonzero(negative & original & ~candidate)),
        }
    return pairs


def run():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    torch.set_num_threads(2)
    torch.set_float32_matmul_precision("high")
    goal = {
        "minimum_domains_for_source_gate": 100, "balanced_accuracy_minimum": 0.90,
        "phishing_recall_minimum": 0.95, "benign_escalation_maximum": 0.10,
    }
    model_folder = ROOT / "artifacts" / "local"
    artifact = model_folder / "v6_deep_link_specialist.pt"
    previous = read_json(REPORTS / "development_results.json")
    if checksum(artifact) != previous["artifact_sha256"] or checksum(CSV) != previous["corpus_sha256"]:
        raise ValueError("The trained checkpoint or development data changed")
    data = load_corpus(include_train=False)
    roles = ("calibration", "decision")
    calibration, decision = cohorts = [Cohort(data, role, goal) for role in roles]
    v5 = FrozenV5(device)
    reference = tuple(v5.score([data.urls[i] for i in part.rows], data.features[part.rows]) for part in cohorts)
    checkpoint = torch.load(artifact, map_location=device, weights_only=True)
    specialist = DeepLinkClassifier(checkpoint["use_query_keys"]).to(device)
    specialist.load_state_dict(checkpoint["state"])
    mean, std = (checkpoint[key].cpu().numpy() for key in ("mean", "std"))
    inputs = encode_inputs(data, mean, std, checkpoint["use_query_keys"], device)
    advanced = tuple(probabilities(specialist, inputs, torch.from_numpy(data.roles[role]).to(device)) for role in roles)
    baseline_detection = reference[1] >= v5.threshold
    baseline_result = decision.evaluate(reference[1], v5.threshold, reference[1], v5.threshold)
    n_phish = baseline_result["all_urls"]["overall"]["tp"]
    recorded = previous["candidates"]["v5_frozen"]["decision"]["all_urls"]["overall"]
    if any(recorded[key] != baseline_result["all_urls"]["overall"][key] for key in ("tp", "tn", "fp", "fn")):
        raise ValueError("Frozen V5 replay does not match the paired development reference")
    results = {}

    for weight in WEIGHTS:
        combined = tuple(weight * new + (1 - weight) * old for new, old in zip(advanced, reference))
        for cap in CALIBRATION_CAPS:
            for fixed in (True, False):
                cutoffs = calibrated_cutoffs(calibration, reference[0], v5.threshold, combined[0], cap, fixed, 100)
                if cutoffs is None:
                    continue
                root_threshold, deep_threshold = cutoffs
                candidate = f"window_{weight:.0%}_{'fixed' if fixed else 'joint'}@{cap:.1%}"
                observed = {
                    name: cohort.evaluate(old, root_threshold, scores, deep_threshold)
                    for name, cohort, old, scores in zip(roles, cohorts, reference, combined)
                }
                ranking = rank(observed["decision"], goal)
                no_overall_regression = observed["decision"]["all_urls"]["overall"]["tp"] >= n_phish
                predicted = np.where(decision.deep, combined[1] >= deep_threshold, reference[1] >= root_threshold)
                results[candidate] = {
                    "weight": weight, "calibration_cap": cap,
                    "root_threshold": root_threshold, "deep_threshold": deep_threshold,
                    "rank": [*ranking[:2], no_overall_regression, *ranking[2:]],
                    "paired_changes": paired_changes(data, decision, baseline_detection, predicted),
                    **observed,
                }
    if not results:
        raise ValueError("No feasible calibration pairs on the full review budget")
    best = max(results, key=lambda name: results[name]["rank"])
    result = results[best]
    baseline_rank = rank(baseline_result, goal)
    improved = tuple(result["rank"]) > (*baseline_rank[:2], True, *baseline_rank[2:])
    selected = best if improved else "v5_frozen"
    write_json(REPORTS / "calibration_refinement.json", {
        "selected": selected, "best_new_candidate": best, "candidates": results,
        "v5_frozen_decision": baseline_result, "artifact_sha256": checksum(artifact),
        "corpus_sha256": checksum(CSV), "validated_on": "fresh V6 development decision groups",
        "prior_blind_scores_used": False,
    })
    if improved:
        write_json(model_folder / "v6_research_policy.json", {
            "candidate": selected, "root_threshold": result["root_threshold"],
            "deep_threshold": result["deep_threshold"], "specialist_weight": result["weight"],
            "specialist_sha256": checksum(artifact),
            "v5_sha256": v5.report["selected_artifact_sha256"], "deployment_approved": False,
        })
    deep = result["decision"]["deep_urls"]["overall"]
    total = result["decision"]["all_urls"]["overall"]
    print(f"Selected {selected}, best new candidate {best}.", flush=True)
    print(f"Deep recall {deep['phishing_recall']:.2%}, deep benign escalation {deep['benign_escalation']:.2%}, "
          f"overall benign escalation {total['benign_escalation']:.2%}.", flush=True)
    print(f"Paired deep-link changes {result['paired_changes']['deep']}.", flush=True)


if __name__ == "__main__":
    run()

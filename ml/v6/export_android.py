"""Export the frozen V6 inference components and harmless Android parity vectors."""

from importlib.resources import files
import json
from pathlib import Path
import struct
from types import SimpleNamespace
from urllib.parse import urlsplit

from v6_data import ROOT, checksum, normalize, read_json
from v6_model import DeepLinkClassifier, FrozenV5, encode_inputs, np, nn, torch
from signals import EXPANDED_NAMES, expanded_features
from train_cnn import tensor_inputs
from ml.src.features import SUSPICIOUS_TOKENS

import onnx
import onnxruntime


class V5Graph(nn.Module):
    def __init__(self, model):
        super().__init__()
        self.model = model

    def forward(self, host, path, structure):
        return self.model(host, path, structure).sigmoid()


class V6Graph(nn.Module):
    """Use fixed Android tensor shapes with the trained model's eval-mode pooling."""

    def __init__(self, model):
        super().__init__()
        self.model = model

    def forward(self, host, windows, query, structure):
        present = windows.ne(0).sum(dim=-1) > 2
        present = torch.cat((torch.ones_like(present[:, :1]), present[:, 1:]), dim=1)
        encoded = self.model.path(windows.reshape(8, 64)).reshape(1, 8, 96)
        maximum = encoded.masked_fill(~present.unsqueeze(-1), -torch.inf).amax(dim=1)
        mean = (encoded * present.unsqueeze(-1)).sum(dim=1) / present.sum(dim=1, keepdim=True)
        last_index = (torch.arange(8, device=host.device) * present).amax(dim=1)
        last = encoded[:, last_index, :].reshape(1, 96)
        pieces = [
            self.model.hostname(host), maximum, mean, last, self.model.structure(structure),
            self.model.query(query),
        ]
        return self.model.output(torch.cat(pieces, dim=-1)).squeeze(-1).sigmoid()


def write_suffix_rules(path):
    original = (files("tldextract") / ".tld_set_snapshot").read_text(encoding="utf-8")
    lines = [
        "// Public Suffix List, repackaged as ASCII for the offline mobile classifier.",
        "// Mozilla Public License 2.0 https://www.mozilla.org/MPL/2.0/",
        "// Source https://publicsuffix.org/list/ as bundled by tldextract 5.1.2.",
    ]
    section = "I"
    for row in original.splitlines():
        if "BEGIN PRIVATE DOMAINS" in row:
            section = "P"
        label = row.split("//", 1)[0].strip()
        if not label:
            continue
        prefix = "!" if label.startswith("!") else "*." if label.startswith("*.") else ""
        ascii_rule = label[len(prefix):].encode("idna").decode("ascii").lower()
        lines.append(f"{section}{prefix}{ascii_rule}")
    path.write_text("\n".join(lines) + "\n", encoding="ascii")


def write_parameters(path, baseline, focused, policy):
    classical = baseline.linear
    vector = classical["vectorizer"].get_params()
    if (classical["feature_set"] != "expanded" or type(classical["vectorizer"]).__name__ != "HashingVectorizer"
            or vector["ngram_range"] != (3, 5) or vector["n_features"] != 2**18
            or vector["analyzer"] != "char" or vector["norm"] != "l2" or vector["alternate_sign"]
            or not vector["binary"] or vector["lowercase"]):
        raise ValueError("The frozen sparse model differs from the mobile preprocessing contract")
    dense = classical["structure_model"]
    lexical = classical["lexical_model"]
    if (dense.n_features_in_ != len(EXPANDED_NAMES) or list(dense.classes_) != [0, 1]
            or list(lexical.classes_) != [0, 1] or lexical.coef_.shape != (1, 2**18)):
        raise ValueError("The frozen classification arrays differ from the mobile bundle contract")
    with path.open("wb") as out:
        def pack(signature, *values):
            out.write(struct.pack(">" + signature, *values))

        out.write(b"PSV6")
        pack("ii5d", 1, len(EXPANDED_NAMES), policy["root_threshold"], policy["deep_threshold"],
             policy["specialist_weight"], baseline.weight, classical["lexical_weight"])
        for values in (baseline.mean, baseline.std, focused["mean"].numpy(), focused["std"].numpy()):
            out.write(np.asarray(values, dtype=">f4").tobytes())
        pack("id", len(SUSPICIOUS_TOKENS), float(dense._baseline_prediction.ravel()[0]))
        for token in SUSPICIOUS_TOKENS:
            encoded = token.encode("ascii")
            pack("B", len(encoded))
            out.write(encoded)
        pack("di", lexical.intercept_[0], lexical.coef_.size)
        out.write(lexical.coef_.astype(">f8").tobytes())
        pack("i", len(dense._predictors))
        for estimators in dense._predictors:
            if len(estimators) != 1:
                raise ValueError("Expected a binary gradient-boost tree")
            nodes = estimators[0].nodes
            pack("i", len(nodes))
            for node in nodes:
                if node["is_categorical"]:
                    raise ValueError("The mobile tree format supports numeric features only")
                if node["is_leaf"]:
                    pack("id", -1, node["value"])
                else:
                    pack("idii", node["feature_idx"], node["num_threshold"], node["left"], node["right"])


def export_graph(model, args, names, dest):
    torch.onnx.export(model.eval(), args, str(dest), input_names=names, output_names=["score"],
                      opset_version=17, dynamo=False, external_data=False)
    onnx.checker.check_model(str(dest))


PARITY_URLS = (
    "https://example.com",
    "http://www.example.org:80/",
    "https://www.example.org:8080/guides/start?language=en&source=help",
    "https://docs.example.co.uk/categories/setup/new?theme=dark",
    "https://tenant.github.io/tutorials/install?edition=student",
    "https://example.net/account/review/session/abcdef?item=123&return_to=%2Fmenu",
    "https://example.org/%E2%98%95/%3Ahelp?origin=site",
    "https://xn--bcher-kva.example/Über/links?q=one+two",
    "https://[2001:db8::1]:8443/references/one",
    "https://192.0.2.100/reference/path-01",
    "https://example.net/" + "guide/" * 50 + "middle/" + "topic/" * 40 + "end",
    "https://example.org/?lang=en&menu=home",
    "https://example.org/review-account/confirm?ref=project",
    "https://museum.example/exhibits/medieval/ticket?date=2026-11-27",
)


def make_inputs(urls, baseline, checkpoint):
    features = np.asarray([expanded_features(url) for url in urls], dtype=np.float32)
    data = SimpleNamespace(urls=urls, features=features)
    old = tensor_inputs(data, baseline.mean, baseline.std, baseline.device)
    new = encode_inputs(data, checkpoint["mean"].numpy(), checkpoint["std"].numpy(), True, baseline.device)
    return features, old, new


def parity_vectors(destination, fixtures, baseline, checkpoint, focused, policy, old_names, new_names):
    options = onnxruntime.SessionOptions()
    options.intra_op_num_threads = options.inter_op_num_threads = 1
    programs = [
        onnxruntime.InferenceSession(str(destination / filename), options, providers=["CPUExecutionProvider"])
        for filename in ("v5_neural.onnx", "v6_path.onnx")
    ]
    urls = [normalize(url)[2] for url in PARITY_URLS]
    features, old, new = make_inputs(urls, baseline, checkpoint)
    reference = baseline.score(urls, features)
    highest = 0.0
    checks = []
    for i, (raw, url) in enumerate(zip(PARITY_URLS, urls)):
        sources = [tuple(t[i:i+1] for t in part) for part in (old, new)]
        with torch.inference_mode():
            expected_old = baseline.neural(*sources[0]).sigmoid().item()
            expected_new = focused(*sources[1]).sigmoid().item()
        outputs = []
        for model, args, names in zip(programs, sources, (old_names, new_names)):
            data = {name: (value.numpy() if name == "structure" else value.long().numpy())
                    for name, value in zip(names, args)}
            outputs.append(float(model.run(None, data)[0][0]))
        highest = max(highest, abs(outputs[0] - expected_old), abs(outputs[1] - expected_new))
        classical = (reference[i] - baseline.weight * expected_old) / (1 - baseline.weight)
        deep = bool(urlsplit(url).path or urlsplit(url).query)
        output = policy["specialist_weight"] * expected_new + (1 - policy["specialist_weight"]) * reference[i] if deep else reference[i]
        checks.append({
            "url": raw, "features": features[i].tolist(), "classical": float(classical),
            "v5Neural": expected_old, "v6Path": expected_new, "score": float(output), "deep": deep,
            "review": bool(output >= (policy["deep_threshold"] if deep else policy["root_threshold"])),
        })
    if highest > 2e-5:
        raise ValueError(f"ONNX changed neural scores by {highest:.8g}")
    fixtures.parent.mkdir(parents=True, exist_ok=True)
    fixtures.write_text(json.dumps(checks, indent=2) + "\n", encoding="utf-8")
    return highest


def main():
    torch.set_num_threads(2)
    checkpoint_dir = ROOT / "artifacts" / "local"
    artifact = checkpoint_dir / "v6_deep_link_specialist.pt"
    policy_path = checkpoint_dir / "v6_research_policy.json"
    policy = read_json(policy_path)
    if checksum(artifact) != policy["specialist_sha256"]:
        raise ValueError("The V6 checkpoint and selected policy do not match")
    baseline = FrozenV5(torch.device("cpu"))
    if baseline.report["selected_artifact_sha256"] != policy["v5_sha256"]:
        raise ValueError("The V5 base checkpoint differs from its recorded identity")
    baseline.neural.eval()
    focused = torch.load(artifact, map_location="cpu", weights_only=True)
    if not focused["use_query_keys"]:
        raise ValueError("The Android graph expects the selected query-aware checkpoint")
    model = DeepLinkClassifier(True).eval()
    model.load_state_dict(focused["state"])
    app = ROOT.parents[1] / "app" / "src"
    destination = app / "main" / "assets" / "url_v6"
    destination.mkdir(parents=True, exist_ok=True)
    old_names = ("host", "path", "structure")
    new_names = ("host", "windows", "query", "structure")
    _, old, new = make_inputs(["https://example.org/guide?section=setup"], baseline, focused)
    export_graph(V5Graph(baseline.neural), tuple(t.long() for t in old[:2]) + (old[2],),
                 old_names, destination / "v5_neural.onnx")
    export_graph(V6Graph(model), tuple(t.long() for t in new[:3]) + (new[3],),
                 new_names, destination / "v6_path.onnx")
    write_parameters(destination / "parameters.bin", baseline, focused, policy)
    write_suffix_rules(destination / "public_suffixes.txt")
    fixtures = app / "test" / "resources" / "v6_parity.json"
    highest = parity_vectors(destination, fixtures, baseline, focused, model, policy, old_names, new_names)
    provenance = {
        "model": "phishsense-url-v6", "candidate": policy["candidate"],
        "research_policy_sha256": checksum(policy_path), "v6_checkpoint_sha256": checksum(artifact),
        "v5_checkpoint_sha256": policy["v5_sha256"],
        "frozen_classical_sha256": baseline.report["linear_artifact_sha256"],
        "file_sha256": {name: checksum(destination / name) for name in
                        ("v5_neural.onnx", "v6_path.onnx", "parameters.bin", "public_suffixes.txt")},
        "export_neural_parity_max_delta": highest,
        "decision": "On-device review signal. Does not issue a high-risk verdict by itself.",
    }
    (destination / "manifest.json").write_text(json.dumps(provenance, indent=2) + "\n", encoding="utf-8")
    print(f"Packaged frozen V6 Android assets. Neural parity maximum delta {highest:.8g}.")


if __name__ == "__main__":
    main()

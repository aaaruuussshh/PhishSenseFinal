"""Path-window specialist for V6 and inference from the existing V5 checkpoint."""

from types import SimpleNamespace
from urllib.parse import unquote, unquote_plus, urlsplit

from v6_data import V5, checksum, read_json

from train_cnn import CharacterEncoder, HOST_WIDTH, URLCNN, joblib, np, nn, probabilities, sequence, tensor_inputs, torch
from train import predict_bundle
from signals import EXPANDED_NAMES


WINDOWS = 8
WIDTH = 64
STRIDE = 48
QUERY_WIDTH = 72


def path_windows(path):
    last = max(0, len(path) - (WIDTH - 2))
    starts = list(range(0, last + 1, STRIDE))
    if starts[-1] != last:
        starts.append(last)
    if len(starts) > WINDOWS:
        starts = [starts[i] for i in np.linspace(0, len(starts) - 1, WINDOWS, dtype=int)]
    return [path[start:start + WIDTH - 2] for start in starts]


def encode_inputs(data, mean, std, use_query, device):
    size = len(data.urls)
    hosts = np.zeros((size, HOST_WIDTH), dtype=np.uint8)
    windows = np.zeros((size, WINDOWS, WIDTH), dtype=np.uint8)
    query = np.zeros((size, QUERY_WIDTH if use_query else 1), dtype=np.uint8)
    padding = np.frombuffer(sequence("", WIDTH), dtype=np.uint8)
    windows[:, :, :len(padding)] = padding
    for i, url in enumerate(data.urls):
        parts = urlsplit(url)
        host = sequence(parts.hostname, HOST_WIDTH)
        hosts[i, :len(host)] = np.frombuffer(host, dtype=np.uint8)
        path = unquote(parts.path, errors="replace")
        for j, window in enumerate(path_windows(path)):
            encoded = sequence(window, WIDTH)
            windows[i, j, :len(encoded)] = np.frombuffer(encoded, dtype=np.uint8)
        if use_query:
            keys = "&".join(unquote_plus(item.split("=", 1)[0]) for item in parts.query.split("&") if item)
            encoded = sequence(keys, QUERY_WIDTH)
            query[i, :len(encoded)] = np.frombuffer(encoded, dtype=np.uint8)
    structure = np.clip((data.features - mean) / std, -20, 20)
    return tuple(torch.from_numpy(values).to(device) for values in (hosts, windows, query, structure))


class DeepLinkClassifier(nn.Module):
    def __init__(self, use_query):
        super().__init__()
        self.hostname = CharacterEncoder()
        self.path = CharacterEncoder()
        self.query = CharacterEncoder() if use_query else None
        self.structure = nn.Sequential(nn.Linear(len(EXPANDED_NAMES), 40), nn.GELU())
        combined = 96 * (4 + int(use_query)) + 40
        self.output = nn.Sequential(
            nn.Linear(combined, 96), nn.LayerNorm(96), nn.GELU(), nn.Dropout(0.22),
            nn.Linear(96, 24), nn.GELU(), nn.Linear(24, 1),
        )

    def forward(self, hosts, windows, query, structure):
        present = windows.ne(0).sum(dim=-1) > 2
        present[:, 0] = True
        active = self.path(windows[present])
        encoded = active.new_zeros((hosts.shape[0], WINDOWS, 96))
        encoded[present] = active
        maximum = encoded.masked_fill(~present.unsqueeze(-1), -torch.inf).amax(dim=1)
        mean = (encoded * present.unsqueeze(-1)).sum(dim=1) / present.sum(dim=1, keepdim=True)
        last_index = torch.arange(WINDOWS, device=windows.device).expand_as(present).masked_fill(~present, 0).amax(dim=1)
        last = encoded[torch.arange(hosts.shape[0], device=hosts.device), last_index]
        host = self.hostname(hosts)
        if self.training:
            host = host * (torch.rand(host.shape[0], 1, device=host.device) > 0.20)
        pieces = [host, maximum, mean, last, self.structure(structure)]
        if self.query is not None:
            keys = self.query(query)
            if self.training:
                keys = keys * (torch.rand(keys.shape[0], 1, device=keys.device) > 0.45)
            pieces.append(keys)
        return self.output(torch.cat(pieces, dim=-1)).squeeze(-1)


class FrozenV5:
    def __init__(self, device):
        self.device = device
        self.report = read_json(V5 / "reports" / "v5_cnn_ranking.json")
        artifacts = V5 / "artifacts" / "local"
        checkpoint_path = artifacts / "v5_cnn_ranking.pt"
        linear_path = artifacts / "v5_expanded.joblib"
        if (checksum(checkpoint_path) != self.report["selected_artifact_sha256"]
                or checksum(linear_path) != self.report["linear_artifact_sha256"]):
            raise ValueError("Frozen V5 artifacts differ from their recorded checksums")
        checkpoint = torch.load(checkpoint_path, map_location=device, weights_only=True)
        self.threshold = checkpoint["threshold"]
        if checkpoint["root_deep_cutoffs"] is not None:
            raise ValueError("Expected the frozen V5 global cutoff")
        self.weight = checkpoint["cnn_weight"]
        self.mean, self.std = (checkpoint[key].cpu().numpy() for key in ("mean", "std"))
        self.neural = URLCNN().to(device)
        self.neural.load_state_dict(checkpoint["state"])
        self.linear = joblib.load(linear_path)

    def score(self, urls, features):
        tensors = tensor_inputs(SimpleNamespace(urls=urls, features=features), self.mean, self.std, self.device)
        rows = torch.arange(len(urls), device=self.device)
        return self.weight * probabilities(self.neural, tensors, rows) + (1 - self.weight) * predict_bundle(
            self.linear, urls, features,
        )

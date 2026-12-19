"""Optional offline vectors for matching user language to guide responsibilities.

No network, model discovery, telemetry requests or query cache. A missing or
incompatible explicitly configured index is an error, never a silent fallback.
"""
import hashlib
import json
from pathlib import Path
import tempfile

from topic_search import topic_rows, features

# Xenova/multilingual-e5-small, revision 761b726dd34fb83930e26aab4e9ac3899aa1fa78.
DIGESTS = {
    "model.onnx": "f80102d3f2a1229f387d3c81909990d8945513e347b0eab049f7de3c6f98c193",
    "tokenizer.json": "0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39",
}


def fingerprint(rows):
    payload = json.dumps([1, DIGESTS, rows], ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(payload.encode()).hexdigest()


def best_per_guide(keys, values):
    """Calibrate with the same independent units that can occupy Focus slots."""
    winners = {}
    for index, key in enumerate(keys):
        guide = key.partition("#")[0]
        if guide not in winners or values[index] > values[winners[guide]]:
            winners[guide] = index
    return list(winners.values())


class SemanticIndex:
    def __init__(self, graph, directory, *, build=False):
        self.path = Path(directory)
        rows = list(topic_rows(graph))
        self.revision = fingerprint(rows)
        self.keys = [key for key, _, _ in rows]
        for name, expected in DIGESTS.items():
            with (self.path / name).open("rb") as f:
                digest = hashlib.sha256()
                for block in iter(lambda: f.read(1024 * 1024), b""):
                    digest.update(block)
            if digest.hexdigest() != expected:
                raise ValueError("Unexpected local semantic model file: " + name)
        try:
            import numpy as np
            import onnxruntime as ort
            from tokenizers import Tokenizer
        except ImportError as exc:
            raise ValueError("Local semantic search needs numpy, tokenizers and onnxruntime") from exc
        self.np = np
        ort.disable_telemetry_events()
        options = ort.SessionOptions()
        options.intra_op_num_threads = 4
        options.inter_op_num_threads = 1
        self.session = ort.InferenceSession(str(self.path / "model.onnx"), options,
                                            providers=["CPUExecutionProvider"])
        self.tokenizer = Tokenizer.from_file(str(self.path / "tokenizer.json"))
        self.tokenizer.enable_padding(pad_id=1, pad_token="<pad>")
        self.tokenizer.enable_truncation(max_length=128)
        target = self.path / "topics.npz"
        if build:
            self.matrix = self.encode([text for _, en, zh in rows for text in (en, zh)])
            with tempfile.NamedTemporaryFile(dir=self.path, delete=False) as f:
                temp = Path(f.name)
                np.savez(f, revision=self.revision, matrix=self.matrix)
            temp.replace(target)
        else:
            with np.load(target, allow_pickle=False) as data:
                if str(data["revision"]) != self.revision:
                    raise ValueError("Guide topics changed. Rebuild the semantic index.")
                self.matrix = data["matrix"]
        if (self.matrix.shape != (2 * len(rows), 384) or self.matrix.dtype != np.float32
                or not np.isfinite(self.matrix).all()):
            raise ValueError("Invalid semantic index matrix")

    def encode(self, texts):
        """Both sides describe a task, so encode them symmetrically."""
        np = self.np
        outputs = []
        for start in range(0, len(texts), 12):
            batch = self.tokenizer.encode_batch(["query: " + t for t in texts[start:start+12]])
            ids = np.asarray([item.ids for item in batch], dtype=np.int64)
            mask = np.asarray([item.attention_mask for item in batch], dtype=np.int64)
            hidden = self.session.run(None, {"input_ids": ids, "attention_mask": mask,
                                             "token_type_ids": np.zeros_like(ids)})[0]
            values = (hidden * mask[:, :, None]).sum(axis=1)
            outputs.append(values / np.maximum(1e-9, np.linalg.norm(values, axis=1, keepdims=True)))
        return np.vstack(outputs).astype(np.float32)

    def search(self, texts):
        """Estimate evidence relative to this query, not an absolute cosine cutoff."""
        np = self.np
        # A single unknown token has a nearest neighbour even when meaningless.
        texts = [t for t in texts if len(features(t)) >= 2]
        if not texts:
            return {}
        # Each role has both languages. Take its better match only once.
        scores = (self.encode(texts) @ self.matrix.T).reshape(len(texts), -1, 2).max(axis=2)
        result = {}
        for text, values in zip(texts, scores):
            winners = best_per_guide(self.keys, values)
            peaks = values[winners]
            z = (peaks - peaks.mean()) / max(float(peaks.std()), .01)
            weights = {}
            for pos in np.argsort(-peaks, kind="stable")[:8]:
                if z[pos] < 1.25:
                    break
                weights[self.keys[winners[pos]]] = min(52., 17 * float(z[pos]) - 12)
            result[text] = weights
        return result

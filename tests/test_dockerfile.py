"""The image must contain every data file the server reads (the board broke silently without call_counts.json)."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_dockerfile_copies_server_data_files():
    docker = (ROOT / "Dockerfile").read_text()
    copied = set(re.findall(r"data/[\w.]+", " ".join(l for l in docker.splitlines() if l.startswith("COPY"))))
    main = (ROOT / "app" / "main.py").read_text()
    needed = {f"data/{n}" for n in re.findall(r'ROOT / "data" / "([\w.]+)"', main)}
    needed |= {"data/corpus.jsonl", "data/vectors_meta.json"}
    assert "data/vectors_*.npy" in docker, "Dockerfile must copy the vector shards"
    assert "data/call_counts.json" in needed
    assert needed <= copied, f"missing in Dockerfile: {needed - copied}"

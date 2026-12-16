"""The image must contain every data file the server reads (the board broke silently without call_counts.json),
must run as uid 1000 with a writable logs/ (Hugging Face Spaces; every model call is logged there), and the
Space's Dockerfile must build the same image as the repo's."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = (ROOT / "Dockerfile").read_text()
SPACE = (ROOT / "deploy" / "hf_space" / "Dockerfile").read_text()


def final_stage(text: str) -> list[str]:
    lines = [l.strip() for l in text.splitlines() if l.strip() and not l.lstrip().startswith("#")]
    start = max(i for i, l in enumerate(lines) if l.startswith("FROM "))
    return [l.replace("--from=src ", "").replace("/src/", "") for l in lines[start:]]


def test_dockerfile_copies_server_data_files():
    copied = " ".join(l for l in REPO.splitlines() if l.startswith("COPY"))
    main = (ROOT / "app" / "main.py").read_text()
    needed = {f"data/{n}" for n in re.findall(r'ROOT / "data" / "([\w.]+)"', main)} | {"data/corpus.jsonl"}
    assert "data/call_counts.json" in needed
    for f in needed:
        assert f in copied, f"missing in Dockerfile: {f}"
    assert "data/vectors_*" in copied                       # shards + vectors_meta.json
    assert "data/query_cache_*" in copied                   # prepared questions for after the API ends


def test_runs_as_uid_1000_with_writable_logs():
    assert "useradd -m -u 1000 user" in REPO and "USER user" in REPO
    assert "chown user:user logs" in REPO
    assert "ENV SUBMISSION_MODE=1" in REPO


def test_space_dockerfile_builds_same_image():
    assert final_stage(SPACE) == final_stage(REPO)
    assert "github.com/madhavzanwar/embeddathon/archive/refs/heads/${REF}.tar.gz" in SPACE
    front = (ROOT / "deploy" / "hf_space" / "README.md").read_text().split("---")[1]
    assert "sdk: docker" in front and "app_port: 7860" in front

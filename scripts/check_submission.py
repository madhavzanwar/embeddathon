"""Final gate. Exit code 1 if anything would break the rules. Run before submitting."""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
problems, notes = [], []
PLACEHOLDERS = {"proxy-injected", "your-key-here"}   # proxy placeholder (the cloud proxy replaces it) and the README example; not secrets


def bad(m):
    problems.append(m)


# 1 real vectors only
meta_p = ROOT / "data" / "vectors_meta.json"
if not meta_p.exists():
    bad("data/vectors_meta.json missing (no real Param 2 vectors yet)")
else:
    meta = json.loads(meta_p.read_text())
    if meta.get("backend") != "param2":
        bad(f"vectors backend is {meta.get('backend')!r}, must be 'param2'")
    sys.path.insert(0, str(ROOT))
    try:
        from app.search import load_index
        c, v, m = load_index(ROOT / "data", ROOT / "data" / "corpus.jsonl")
        notes.append(f"index: {len(c)} records embedded ({m.get('embedded_text')}) of {m.get('corpus_records_total', len(c))}")
    except Exception as e:  # noqa
        bad(f"vectors do not match data/corpus.jsonl: {e}")
qc = ROOT / "data" / "query_cache_meta.json"
if not qc.exists():
    bad("prepared questions missing (data/query_cache_*): run scripts/cache_queries.py BEFORE the API ends, "
        "or the demo cannot do meaning search after 17 Dec 6 pm IST")
elif json.loads(qc.read_text()).get("backend") != "param2":
    bad("prepared questions are not Param 2 vectors")
if (ROOT / "data" / "standin").exists():
    notes.append("data/standin exists locally (gitignored); make sure it is not deployed")

# 2 adapter really implemented
src = (ROOT / "app" / "param2.py").read_text()
if "TODO(API-FORMAT)" in re.sub(r'""".*?"""', "", src, flags=re.S):
    bad("param2.py still has TODO(API-FORMAT) in code")
if "raise NotConfigured(\"Param 2 API format not implemented yet" in src:
    bad("real Param 2 backend still unimplemented")

# 3 no other model libraries / services
BANNED = r"sentence[-_]transformers|torch|transformers|openai|anthropic|chromadb|faiss|cohere|google[-_]generativeai|langchain|llama|ollama|whisper|googletrans|deep[-_]translator|tesseract|pytesseract|speech"
for f in ("requirements.txt", "requirements-dev.txt"):
    for line in (ROOT / f).read_text().splitlines():
        if re.search(BANNED, line, re.I) and not line.strip().startswith("#"):
            bad(f"{f}: banned dependency: {line}")
for p in list((ROOT / "app").rglob("*.py")) + list((ROOT / "app" / "static").glob("*.js")):
    t = p.read_text(errors="ignore")
    if re.search(r"webkitSpeechRecognition|SpeechRecognition|translate\.googleapis|from openai|import openai", t):
        bad(f"{p.relative_to(ROOT)}: forbidden AI/voice/translation usage")

# 4 cut-off calibrated from real data
cfg = json.loads((ROOT / "config.json").read_text())
if cfg["not_sure"].get("min_top1_cosine") is None:
    bad("config.json not_sure.min_top1_cosine not calibrated")

# 5 saved examples must be real Param 2 and labelled
sv = json.loads((ROOT / "app" / "saved_examples.json").read_text())
for e in sv.get("examples", []):
    if e.get("backend") != "param2" or not e.get("saved_on"):
        bad(f"saved example {e.get('query')!r} not labelled as param2 with a date")

# 6 secrets
tracked = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout.split()
if ".env" in tracked:
    bad(".env is tracked by git")
for f in tracked:
    p = ROOT / f
    if p.suffix in {".npy", ".parquet"} or not p.is_file():
        continue
    t = p.read_text(errors="ignore")
    # same line only; a key-like value (8+ key characters, quotes allowed). Placeholders like `...` don't count.
    for m in re.finditer(r"BHARATGEN_API_KEY[ \t]*=[ \t]*[\"']?([A-Za-z0-9_\-.]{8,})", t):
        if m.group(1) in PLACEHOLDERS:
            continue
        bad(f"{f}: BHARATGEN_API_KEY has a key-like value")
hist = subprocess.run(["git", "log", "-p", "--all"], cwd=ROOT, capture_output=True, text=True).stdout
if any(m.group(1) not in PLACEHOLDERS
       for m in re.finditer(r"^\+.*BHARATGEN_API_KEY\s*=\s*([A-Za-z0-9_\-]{8,})", hist, re.M)):
    bad("a key-like value appears in git history")

# 7 README disclosures
rd = (ROOT / "README.md").read_text()
for must in ("WhatsApp", "Param 2", "model call"):
    if must.lower() not in rd.lower():
        bad(f"README missing mention of {must!r}")

print("\n".join(f"NOTE: {n}" for n in notes))
if problems:
    print("\n".join(f"FAIL: {p}" for p in problems))
    sys.exit(1)
print("check_submission: all checks passed")

"""API-day runbook: from "the key works" to "ready to submit" in one resumable command.

  python scripts/api_day.py                    # real Param 2 run (needs the real adapter + key)
  python scripts/api_day.py --rehearsal        # same chain on the STAND-IN: proves the plumbing, writes nothing
                                               # that ships (data/standin/rehearsal, reports/standin/rehearsal)
  python scripts/api_day.py --status           # what is done / next
  python scripts/api_day.py --from embed       # redo from a step (earlier results kept)
  options: --budget-hours 2.0 (embedding time allowed)  --skip-compare  --yes (no pause before embedding)

Each step stops the run on failure with the reason; run the same command again to continue from that step.
State: logs/api_day_state.json (real) or logs/api_day_rehearsal.json. Nothing here ever falls back to the stand-in
in a real run: the adapter refuses, and every step checks the backend it got.

Steps:
  preflight  key present, adapter implemented, API not ended, corpus present, git tree clean (warning only)
  probe      scripts/probe_api.py -> reports/api_probe.json (dim, texts/s, batch and length limits)
  lengths    longest record text must fit the measured length limit
  compare    scripts/compare_fields.py -> which text field to embed (rule fixed in advance)
  plan       how many records fit in --budget-hours at 70% of the measured speed (first N records, balanced)
  embed      scripts/embed_corpus.py --field <winner> --limit <N> --batch <measured>   (resumable)
  smoke      load the index, 3 searches (mr/hi/en): non-empty results, sane scores, latency
  prepare    scripts/cache_queries.py -> data/query_cache_* (about 700 likely questions, for after the API ends)
  evaluate   scripts/evaluate.py -> reports/EVALUATION_DRAFT.md
  calibrate  scripts/calibrate.py -> config.json not_sure cut-offs
  examples   scripts/capture_examples.py -> app/saved_examples.json
  readme     scripts/gen_readme_calls.py --write-readme -> README call counts
  check      scripts/check_submission.py (lists what is still missing; does not stop the run)
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = sys.executable
STEPS = ["preflight", "probe", "lengths", "compare", "plan", "embed", "smoke", "prepare", "evaluate", "calibrate", "examples", "readme", "check"]


class Stop(Exception):
    pass


def read_env_key(path: Path) -> str:
    """BHARATGEN_API_KEY from a .env file (KEY=value lines, optional quotes). The value is never printed."""
    if not path.exists():
        return ""
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\s*(?:export\s+)?BHARATGEN_API_KEY\s*=\s*(.*)$", line)
        if m:
            return m.group(1).strip().strip("'\"")
    return ""


class Run:
    def __init__(self, a):
        self.a, self.reh = a, a.rehearsal
        self.state_p = ROOT / "logs" / ("api_day_rehearsal.json" if self.reh else "api_day_state.json")
        self.state = json.loads(self.state_p.read_text()) if self.state_p.exists() else {}
        self.rep = ROOT / "reports" / ("standin/rehearsal" if self.reh else "")
        self.vec = ROOT / "data" / ("standin/rehearsal" if self.reh else "")
        self.env = {**os.environ}
        if self.reh:
            self.env.update(EMBED_BACKEND="hash_standin", MODEL_CALL_LOG=str(ROOT / "logs" / "rehearsal_calls.jsonl"))
            self.env.pop("SUBMISSION_MODE", None)
        else:
            self.env["EMBED_BACKEND"] = "param2"
            if not self.env.get("BHARATGEN_API_KEY"):              # nothing else reads .env: pass the key on
                k = read_env_key(ROOT / ".env")
                if k:
                    self.env["BHARATGEN_API_KEY"] = k

    # -------------------------------------------------------------- helpers
    def save(self, step, status, **info):
        self.state[step] = {"status": status, "at": datetime.now(timezone.utc).isoformat(timespec="seconds"), **info}
        self.state_p.parent.mkdir(parents=True, exist_ok=True)
        self.state_p.write_text(json.dumps(self.state, indent=1))

    def sh(self, *args, ok=(0,)) -> subprocess.CompletedProcess:
        print("  $", " ".join(str(x) for x in args), flush=True)
        r = subprocess.run([str(x) for x in args], cwd=ROOT, env=self.env, text=True, capture_output=True)
        tail = "\n".join((r.stdout + r.stderr).strip().splitlines()[-15:])
        if tail:
            print("    " + tail.replace("\n", "\n    "), flush=True)
        if r.returncode not in ok:
            raise Stop(f"command failed (exit {r.returncode}): {' '.join(str(x) for x in args)}")
        return r

    def info(self, step, key, default=None):
        return self.state.get(step, {}).get(key, default)

    # -------------------------------------------------------------- steps
    def preflight(self):
        sys.path.insert(0, str(ROOT))
        from app.param2 import _api_ended  # noqa
        if not (ROOT / "data" / "corpus.jsonl").exists():
            raise Stop("data/corpus.jsonl missing")
        if self.reh:
            return {"mode": "rehearsal (stand-in)"}
        src = re.sub(r'""".*?"""', "", (ROOT / "app" / "param2.py").read_text(), flags=re.S)
        if "TODO(API-FORMAT)" in src:
            raise Stop("app/param2.py still has TODO(API-FORMAT): implement the real call from the API docs first")
        if not self.env.get("BHARATGEN_API_KEY"):
            raise Stop("BHARATGEN_API_KEY not set (environment or .env)")
        if _api_ended():
            raise Stop("API access period has ended (config api_end_iso)")
        dirty = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, text=True, capture_output=True).stdout.strip()
        free_gb = shutil.disk_usage(ROOT).free / 1e9
        if free_gb < 2:
            raise Stop(f"only {free_gb:.1f} GB free disk")
        from app.param2 import spent  # noqa
        return {"git_dirty": bool(dirty), "free_gb": round(free_gb, 1), "spent_per_our_log": spent(),
                "note": "the portal's SPENT/REMAINING is the truth; our log only counts calls made by this project"}

    def probe(self):
        self.sh(PY, "scripts/probe_api.py", *(["--allow-standin"] if self.reh else []))
        p = ROOT / "reports" / ("standin" if self.reh else "") / "api_probe.json"
        f = json.loads(p.read_text())
        if not f.get("ok") or not f.get("batches"):
            raise Stop(f"probe failed: {f.get('error')}")
        if f["backend"] != ("hash_standin" if self.reh else "param2"):
            raise Stop(f"probe ran on {f['backend']}")
        if abs(f.get("determinism_cos", 1) - 1) > 1e-3:
            print("  WARNING: same text twice gives different vectors (cos %.5f)" % f["determinism_cos"])
        return {k: f.get(k) for k in ("dim", "best_batch", "best_texts_per_s", "max_ok_batch", "max_ok_chars",
                                      "query_latency_ms_p50", "query_vs_document_cos")}

    def lengths(self):
        lim = self.info("probe", "max_ok_chars")
        rows = [json.loads(l) for l in open(ROOT / "data" / "corpus.jsonl", encoding="utf-8")]
        longest = max(max(len(r["embed_text"]), len(r["embed_text_q"])) for r in rows)
        if lim is not None and longest > lim:
            raise Stop(f"longest record text is {longest} chars, API accepted only {lim}")
        return {"longest_chars": longest, "limit_tested": lim}

    def batch(self):
        return int(min(self.info("probe", "max_ok_batch") or 32, 128))   # fewer requests (rate limit 600 per window)

    def compare(self):
        n = self.a.compare_records if self.a.compare_records is not None else (2000 if self.reh else 0)
        if self.a.skip_compare or n == 0:
            return {"winner": "embed_text", "why": "skipped: default 'crop: question' (the comparison costs about "
                    "0.0027 credits per record; pass --compare-records N to run it)"}
        self.sh(PY, "scripts/compare_fields.py", *(["--standin"] if self.reh else []), "--batch", self.batch(), "--n", n)
        f = json.loads((ROOT / "reports" / ("standin" if self.reh else "") / "field_choice.json").read_text())
        return {"winner": f["winner"], "why": f["why"],
                "hits": {k: v["hits_at_3"] for k, v in f["fields"].items()}}

    def plan(self):
        """Records to embed: the most that fit BOTH the time budget and the cost budget (API credits)."""
        field = self.info("compare", "winner", "embed_text")
        lens = [len(json.loads(l)[field]) for l in open(ROOT / "data" / "corpus.jsonl", encoding="utf-8")]
        total = len(lens)
        rate = float(self.info("probe", "best_texts_per_s") or 1) * 0.7
        fit_time = int(rate * self.a.budget_hours * 3600)
        p2 = json.loads((ROOT / "config.json").read_text())["param2"]
        per_char = p2["tokens_per_char_measured"] * p2["cost_per_token"] * 1.05      # 5% safety margin
        fit_cost, run = 0, 0.0
        for n_chars in lens:                                   # corpus order: the first N records are embedded
            run += n_chars * per_char
            if run > self.a.corpus_budget:
                break
            fit_cost += 1
        n = min(total, fit_time, fit_cost)
        n -= n % 3
        if n < 3000:
            raise Stop(f"only {n} records fit (time {fit_time}, cost {fit_cost}): raise --budget-hours / --corpus-budget")
        est = sum(lens[:n]) * per_char
        return {"limit": n, "of": total, "limited_by": "cost" if fit_cost <= fit_time else "time",
                "est_cost": round(est, 2), "corpus_budget": self.a.corpus_budget, "max_cost": round(self.a.corpus_budget, 2),
                "safe_texts_per_s": round(rate, 2), "est_minutes": round(n / rate / 60, 1),
                "note": "first N records = balanced mr/hi/en (round-robin order)"}

    def embed(self):
        n, field = self.info("plan", "limit"), self.info("compare", "winner", "embed_text")
        if not self.reh and not self.a.yes:
            print(f"  About to embed {n} records ({field}) with Param 2, about {self.info('plan', 'est_minutes')} min. "
                  f"Ctrl-C now to stop; continuing in 10 s.", flush=True)
            time.sleep(10)
        cap = [] if self.reh else ["--max-cost", self.info("plan", "max_cost")]
        r = self.sh(PY, "scripts/embed_corpus.py", "--field", field, "--limit", n, "--batch", self.batch(), *cap,
                    "--out", self.vec, *(["--backend", "hash_standin"] if self.reh else ["--backend", "param2"]), ok=(0, 3))
        if r.returncode == 3:
            raise Stop("embedding stopped (time limit or cost cap); progress kept: run the same command again, "
                       "or raise --corpus-budget and run with --from plan")
        meta = json.loads((self.vec / "vectors_meta.json").read_text())
        if meta["backend"] != ("hash_standin" if self.reh else "param2") or meta["count"] != n:
            raise Stop(f"unexpected vectors: {meta}")
        sizes = [(self.vec / f).stat().st_size / 1e6 for f in (meta.get("shards") or ["vectors.npy"])]
        if max(sizes) > 95:
            print(f"  WARNING: a vector file is {max(sizes):.0f} MB; GitHub refuses files over 100 MB.", flush=True)
        return {"count": meta["count"], "dim": meta["dim"], "field": meta["embedded_field"],
                "vectors_mb": round(sum(sizes), 1), "vector_files": len(sizes)}

    def smoke(self):
        code = (
            "import json,sys,time;sys.path.insert(0,'.');from pathlib import Path\n"
            "from app.param2 import Embedder;from app.search import Searcher,load_index\n"
            f"c,v,m=load_index(Path({str(self.vec)!r}),Path('data/corpus.jsonl'))\n"
            "S=Searcher(c,v,m,Embedder(backend=m['backend']),{**json.load(open('config.json')),'not_sure':{'min_top1_cosine':None}})\n"
            "out=[]\n"
            "for q,l in [('कापसावरील गुलाबी बोंडअळी नियंत्रण','mr'),('गेहूं में पीला रतुआ','hi'),('onion thrips control','en')]:\n"
            "  t=time.perf_counter();r=S.meaning_search(q,l);ms=(time.perf_counter()-t)*1000\n"
            "  assert r['results'],q\n"
            "  out.append({'q':q,'top1':round(r['top1'],4),'ms':round(ms),'top':r['results'][0]['question'][:60],'crop':r['results'][0]['crop']})\n"
            "print(json.dumps(out,ensure_ascii=False))\n")
        r = self.sh(PY, "-c", code)
        res = json.loads(r.stdout.strip().splitlines()[-1])
        if any(not (-1.0 <= x["top1"] <= 1.0001) for x in res):
            raise Stop(f"cosine out of range: {res}")
        return {"searches": res}

    def evaluate(self):
        self.sh(PY, "scripts/evaluate.py", "--vectors-dir", self.vec, *(["--out-dir", self.rep] if self.reh else []))
        return {"report": str((self.rep / ("EVAL_STANDIN.md" if self.reh else "EVALUATION_DRAFT.md")).relative_to(ROOT))}

    def calibrate(self):
        if self.reh:
            r = self.sh(PY, "scripts/calibrate.py", "--standin-dry-run", "--vectors-dir", self.vec)
            return {"dry_run": r.stdout.strip().splitlines()[-1][:300]}
        self.sh(PY, "scripts/calibrate.py")
        ns = json.loads((ROOT / "config.json").read_text())["not_sure"]
        if ns.get("min_top1_cosine") is None:
            raise Stop("calibration wrote no cut-off")
        return {k: ns.get(k) for k in ("min_top1_cosine", "weak_min_top1_cosine", "sure_share", "sure_wrong_rate", "weak_wrong_rate")}

    def examples(self):
        if self.reh:
            return {"skipped": "stand-in results are never saved as examples"}
        self.sh(PY, "scripts/capture_examples.py")
        return {"saved": len(json.loads((ROOT / "app" / "saved_examples.json").read_text())["examples"])}

    def prepare(self):
        """Prepared questions for after the API ends (app/query_cache.py): about 700 query calls."""
        self.sh(PY, "scripts/cache_queries.py", "--vec-dir", self.vec, *(["--standin"] if self.reh else []), "--batch", self.batch())
        m = json.loads((self.vec / "query_cache_meta.json").read_text())
        if m["backend"] != ("hash_standin" if self.reh else "param2"):
            raise Stop(f"unexpected prepared-question vectors: {m}")
        return {"count": m["count"], "by_source": m["by_source"]}

    def readme(self):
        if self.reh:
            r = self.sh(PY, "scripts/gen_readme_calls.py", ROOT / "logs" / "rehearsal_calls.jsonl")
            return {"preview_only": r.stdout.strip().splitlines()[-1]}
        self.sh(PY, "scripts/gen_readme_calls.py", "--write-readme")
        return {"written": "README.md MODEL-CALLS block"}

    def check(self):
        r = self.sh(PY, "scripts/check_submission.py", ok=(0, 1))
        fails = [l for l in r.stdout.splitlines() if l.startswith("FAIL")]
        return {"passed": r.returncode == 0, "fails": fails}

    # -------------------------------------------------------------- driver
    def go(self):
        start = STEPS.index(self.a.from_step) if self.a.from_step else next(
            (i for i, s in enumerate(STEPS) if self.state.get(s, {}).get("status") != "done"), len(STEPS))
        for s in STEPS[start:]:
            print(f"\n== {s}{'  (REHEARSAL, stand-in)' if self.reh else ''}", flush=True)
            t = time.time()
            try:
                info = getattr(self, s)() or {}
            except Stop as e:
                self.save(s, "failed", reason=str(e))
                print(f"STOPPED at '{s}': {e}\nFix it, then run the same command again.", flush=True)
                return 1
            except KeyboardInterrupt:
                self.save(s, "interrupted")
                print("interrupted; progress kept", flush=True)
                return 130
            self.save(s, "done", seconds=round(time.time() - t, 1), **info)
            print(f"   ok: {json.dumps(info, ensure_ascii=False)[:400]}", flush=True)
        print("\nAll steps done." + (" REHEARSAL ONLY: nothing here is a Param 2 result." if self.reh else
              " Next: read reports/EVALUATION_DRAFT.md, write EVALUATION.md, commit, deploy, submit."))
        return 0

    def status(self):
        for s in STEPS:
            st = self.state.get(s)
            print(f"{s:10} {st['status'] + ' ' + st['at'] if st else '-'}")
        return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rehearsal", action="store_true")
    ap.add_argument("--status", action="store_true")
    ap.add_argument("--from", dest="from_step", choices=STEPS)
    ap.add_argument("--budget-hours", type=float, default=2.0)
    ap.add_argument("--skip-compare", action="store_true")
    ap.add_argument("--corpus-budget", type=float, default=75.0,
                    help="API credits the corpus embedding may use (portal BUDGET is 100 in total; see API_DAY.md)")
    ap.add_argument("--compare-records", type=int, default=None,
                    help="records for the field comparison (real run default 0 = skipped, to save credits)")
    ap.add_argument("--yes", action="store_true")
    a = ap.parse_args(argv)
    r = Run(a)
    return r.status() if a.status else r.go()


if __name__ == "__main__":
    sys.exit(main())

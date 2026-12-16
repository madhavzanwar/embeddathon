"""Calibrate the "not sure" cut-offs from HUMAN judgements (reports/manual_review.csv), no API calls.

The owner/teammate fill column judge_0_1_2 for every row: 0 = wrong, 1 = partly right, 2 = right.
A test question counts as answered correctly when one of its 3 shown MEANING results is judged right
(2; with --accept-partial also 1). Off-topic questions (eval/oos_questions.jsonl) are always wrong.
Scores are the raw top-1 cosine (what the app checks), recomputed from the saved Param 2 vectors of the
prepared questions (data/query_cache_*), so no API credit is used.

Writes reports/HUMAN_EVAL.md (hit rates by language/script for meaning AND word search, judged by people).
With --write it also sets config.json not_sure (otherwise it only prints the suggestion).
Usage: python scripts/calibrate_human.py [--write] [--accept-partial] [--max-wrong-sure 0.10]
       [--max-wrong-weak 0.5] [--min-queries 40] [--csv reports/manual_review.csv]"""
import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

JUDGE = "judge_0_1_2"


def judged_queries(rows: list[dict], accept: int = 2) -> tuple[dict, list[str]]:
    """Group CSV rows by question. Only questions with EVERY row judged are used.
    Returns ({qid: {question, lang, script, hit: {method: {1: bool, 3: bool}}}}, [incomplete qids])."""
    by = defaultdict(list)
    for r in rows:
        by[r["qid"]].append(r)
    out, incomplete = {}, []
    for qid, rs in by.items():
        vals = [(r.get(JUDGE) or "").strip() for r in rs]
        if any(v not in ("0", "1", "2") for v in vals):
            incomplete.append(qid)
            continue
        hit = {}
        for m in ("meaning", "words"):
            ms = sorted((int(r["rank"]), int(r[JUDGE])) for r in rs if r["method"] == m)
            hit[m] = {1: any(rank == 1 and j >= accept for rank, j in ms),
                      3: any(rank <= 3 and j >= accept for rank, j in ms)}
        r0 = rs[0]
        out[qid] = {"question": r0["question"], "lang": r0["lang"], "script": r0["script"], "hit": hit}
    return out, sorted(incomplete)


def hit_table(qs: dict) -> list[dict]:
    """Hit rates per (lang, script) group for both methods."""
    g = defaultdict(list)
    for q in qs.values():
        g[(q["lang"], q["script"])].append(q)
    table = []
    for (lang, script), items in sorted(g.items()):
        n = len(items)
        pct = lambda m, k: round(100 * sum(q["hit"][m][k] for q in items) / n)
        table.append({"lang": lang, "script": script, "n": n,
                      "words1": pct("words", 1), "words3": pct("words", 3),
                      "meaning1": pct("meaning", 1), "meaning3": pct("meaning", 3)})
    return table


def main() -> None:  # pragma: no cover (needs the real data files)
    import numpy as np
    from app.query_cache import QueryCache
    from app.search import choose_tiers, load_index

    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=str(ROOT / "reports" / "manual_review.csv"))
    ap.add_argument("--accept-partial", action="store_true", help="count 'partly right' (1) as right")
    ap.add_argument("--max-wrong-sure", type=float, default=0.10)
    ap.add_argument("--max-wrong-weak", type=float, default=0.50)
    ap.add_argument("--min-queries", type=int, default=40)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--report", default=str(ROOT / "reports" / "HUMAN_EVAL.md"))
    a = ap.parse_args()

    rows = list(csv.DictReader(open(a.csv, encoding="utf-8")))
    qs, incomplete = judged_queries(rows, 1 if a.accept_partial else 2)
    print(f"judged questions: {len(qs)}; not fully judged (skipped): {len(incomplete)}")
    if len(qs) < a.min_queries:
        sys.exit(f"refusing: only {len(qs)} fully judged questions (< --min-queries {a.min_queries}). "
                 f"Fill column {JUDGE} (0/1/2) in {a.csv}.")

    corpus, vecs, meta = load_index(ROOT / "data", ROOT / "data" / "corpus.jsonl")
    if meta["backend"] != "param2":
        sys.exit("refusing: vectors are not Param 2")
    qc = QueryCache.load(ROOT / "data", meta)
    if qc is None:
        sys.exit("refusing: prepared-question vectors missing (run scripts/cache_queries.py)")
    V = np.asarray(vecs, dtype=np.float32)
    top1 = lambda q: None if qc.get(q) is None else float((V @ np.asarray(qc.get(q), dtype=np.float32)).max())

    cal, missing = [], []
    for qid, q in qs.items():
        t = top1(q["question"])
        (missing.append(qid) if t is None else cal.append((t, q["hit"]["meaning"][3], "judged")))
    oos = [json.loads(l) for l in open(ROOT / "eval" / "oos_questions.jsonl", encoding="utf-8") if l.strip()]
    for o in oos:
        t = top1(o["question"])
        (missing.append(o["id"]) if t is None else cal.append((t, False, "oos")))
    if missing:
        print(f"no saved vector (skipped, would need the API): {missing}")

    r = choose_tiers([(t, ok) for t, ok, _ in cal], a.max_wrong_sure, a.max_wrong_weak)
    n_j = sum(1 for *_, s in cal if s == "judged")
    n_o = sum(1 for *_, s in cal if s == "oos")
    accept = "right or partly right" if a.accept_partial else "right"
    tiers = {"min_top1_cosine": r["min_top1_cosine"], "weak_min_top1_cosine": r["weak_min_top1_cosine"],
             "min_margin_top1_top3": None,
             "calibrated_on": f"HUMAN judgements: {n_j} test questions (correct = a shown top-3 meaning result judged "
                              f"{accept}) + {n_o} off-topic (always wrong); Param 2 vectors ({meta.get('model')})",
             "max_wrong_sure": a.max_wrong_sure, "max_wrong_weak": a.max_wrong_weak,
             **{k: v for k, v in r.items() if k not in ("min_top1_cosine", "weak_min_top1_cosine")}}

    table = hit_table(qs)
    md = ["# Evaluation judged by people", "",
          f"Source: `{Path(a.csv).name}`, every shown result judged 0 / 1 / 2 by the team. "
          f"A question counts as found when a shown result is judged **{accept}**. "
          f"{len(qs)} questions fully judged. Small sample: indicative only.", "",
          "| Language | Written in | N | Words hit@1 | Words hit@3 | Meaning hit@1 | Meaning hit@3 |",
          "|---|---|---|---|---|---|---|"]
    md += [f"| {t['lang']} | {t['script']} | {t['n']} | {t['words1']}% | {t['words3']}% | {t['meaning1']}% | {t['meaning3']}% |"
           for t in table]
    sure = f"{r['min_top1_cosine']:.4f}" if r["min_top1_cosine"] <= 1 else "none (no score reaches it)"
    md += ["", "## \"Not sure\" cut-offs from these judgements", "",
           f"- sure: top-1 cosine >= {sure} ({100 * r['sure_share']:.0f}% of questions; wrong among them: "
           f"{'-' if r['sure_wrong_rate'] is None else f'{100 * r['sure_wrong_rate']:.0f}%'}; cap {a.max_wrong_sure:.0%})",
           f"- weak: top-1 cosine >= {r['weak_min_top1_cosine']:.4f} ({100 * r['weak_share']:.0f}% of questions; wrong among them: "
           f"{'-' if r['weak_wrong_rate'] is None else f'{100 * r['weak_wrong_rate']:.0f}%'}; cap {a.max_wrong_weak:.0%})",
           f"- below: \"not sure\" + KCC helpline. Rows: {n_j} judged test questions + {n_o} off-topic.",
           f"- {'Written to config.json.' if a.write else 'Suggestion only; config.json not changed (run with --write).'}"]
    Path(a.report).write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))

    if a.write:
        cfg = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
        cfg["not_sure"] = tiers
        (ROOT / "config.json").write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print("config.json updated. Next: BHARATGEN_API_KEY=... python scripts/capture_examples.py; "
              "NODE_PATH=$(npm root -g) node docs/diagram/render.js")


if __name__ == "__main__":
    main()

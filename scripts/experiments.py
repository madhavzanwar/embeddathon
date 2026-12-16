"""Report-only experiments (17 Dec): could ranking or the query's wording find better past answers?
Nothing here changes the app or config.json. Results go to reports/experiments.md and .json.

A. Rank fusion (no API): merge the meaning list (cosine, top 50) and the word list (BM25, top 20) by
   reciprocal rank fusion, score = 1/(60 + rank_meaning) + 1/(60 + rank_words). 60 is the usual constant;
   it was fixed before the run and NOT tuned. Uses the saved Param 2 query vectors (data/query_cache_*).
B. Query wording (needs the API, about 1,100 short query texts): documents were embedded as
   "crop: question" + answer, but queries are embedded as typed. Two variants, fixed before the run:
     B1 "crop: question"  - crop label found by word rules (app/agri_words.py); unchanged if 0 or 2+ crops found
     B2 "FARMER ASKED ABOUT question" - the opening most KCC questions use
Measured on: the 84 test questions (weak automatic match, as in evaluate.py), the 450 held-out KCC questions
(same crop + answer-word overlap >= 0.25), and the 16 off-topic questions (how many would pass the current
"weak" cut-off). All are proxies, not human judgements.
Rule written BEFORE the run: a change would be worth adopting after the competition only if it gains >= 3
of the 84 test questions AND >= 3 percentage points on held-out, without letting more off-topic questions
through. Even then it is not shipped now: the teammate's manual marks describe the current ranking.
LIMIT: the 84 questions were already used to choose the embedded field and the cut-offs.

Usage: BHARATGEN_API_KEY=... python scripts/experiments.py [--no-api]"""
import argparse
import json
import math
import statistics
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.param2 import Embedder  # noqa: E402
from app.query_cache import QueryCache, split_words  # noqa: E402
from app.search import CONFIG, Searcher, _is_devanagari, load_index  # noqa: E402
from app.textutil import tokens  # noqa: E402
from scripts.evalcore import heldout_hit, weak_match  # noqa: E402

RRF_K = 60
MIN_GAIN_Q, MIN_GAIN_PP = 3, 3.0


def rrf(lists: list[list[int]], k: int = RRF_K) -> list[int]:
    """Reciprocal rank fusion of ranked index lists (rank 1 = best). Ties keep first-seen order."""
    score: dict[int, float] = {}
    for lst in lists:
        for r, i in enumerate(lst, 1):
            score[i] = score.get(i, 0.0) + 1.0 / (k + r)
    return sorted(score, key=lambda i: -score[i])


def sign_test(wins: int, losses: int) -> float:
    """Two-sided exact sign test on discordant pairs."""
    n = wins + losses
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, j) for j in range(min(wins, losses) + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def fmt_p(p: float) -> str:
    return "<0.001" if p < 0.001 else f"{p:.2f}"


PARTIAL = ROOT / "data" / "partial" / "experiments_vectors.npz"   # gitignored; finished batches survive a rerun


def embed_batch(emb, texts: list[str], tries: int = 5) -> np.ndarray:
    """Embed one batch, retrying on API errors; reuse vectors saved by an earlier, interrupted run."""
    import hashlib
    import time
    from app.param2 import EmbedError
    k = hashlib.sha256("\x1f".join(texts).encode()).hexdigest()
    saved = dict(np.load(PARTIAL)) if PARTIAL.exists() else {}
    if k in saved:
        return saved[k]
    for t in range(tries):
        try:
            v = emb.embed(texts, kind="query")
            break
        except EmbedError:
            if t == tries - 1:
                raise
            time.sleep(5 * (t + 1))
    saved[k] = v
    PARTIAL.parent.mkdir(parents=True, exist_ok=True)
    np.savez(PARTIAL, **saved)
    return v


def jl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-api", action="store_true", help="run experiment A only")
    a = ap.parse_args()

    corpus, vecs, meta = load_index(ROOT / "data", ROOT / "data" / "corpus.jsonl")
    if meta["backend"] != "param2":
        sys.exit("refusing: vectors are not Param 2")
    cache = QueryCache.load(ROOT / "data", meta)
    if cache is None:
        sys.exit("no query cache")
    S = Searcher(corpus, vecs, meta, None)
    weak_cut = CONFIG["not_sure"]["weak_min_top1_cosine"] if "weak_min_top1_cosine" in CONFIG.get("not_sure", {}) else None

    test = jl(ROOT / "eval" / "questions_draft.jsonl") + jl(ROOT / "eval" / "questions_romanised_draft.jsonl")
    test = [q for q in test if any(weak_match(r, q) for r in corpus)]          # answerable only, as in evaluate.py
    held = [{**h, "lang": h["answer_lang"]} for h in jl(ROOT / "data" / "heldout.jsonl")]
    oos = jl(ROOT / "eval" / "oos_questions.jsonl")
    sets = {"test": test, "heldout": held, "oos": oos}

    def ok(name, q, rows):
        if name == "test":
            return any(weak_match(r, q) for r in rows[:3])
        if name == "heldout":
            return any(heldout_hit(r, q, tokens) for r in rows[:3])
        return False

    def word_idx(q):
        hits = (S.bm25_ans if _is_devanagari(q) else S.bm25).search(q, 20)
        return S._dedupe([i for i, _ in hits], corpus)

    def run(name, qs, vec_of):
        """Per question: (app meaning hit, fusion hit, words hit, top1)."""
        out = []
        for q in qs:
            v = vec_of(q)
            m = S.meaning_search(q["question"], q["lang"], qvec=v)
            v = v / max(float(np.linalg.norm(v)), 1e-9)
            cos = vecs @ v
            cand = S._dedupe([int(i) for i in np.argsort(-cos)[:50]], corpus)
            w = word_idx(q["question"])
            fused = S._dedupe(rrf([cand, w]), corpus)[:3]
            out.append({"meaning": ok(name, q, m["results"]), "fusion": ok(name, q, [corpus[i] for i in fused]),
                        "words": ok(name, q, [corpus[i] for i in w[:3]]), "top1": m["top1"]})
        return out

    missing = [q["question"] for s in sets.values() for q in s if cache.get(q["question"]) is None]
    if missing:
        sys.exit(f"{len(missing)} questions have no saved vector, e.g. {missing[:3]}")
    base = {n: run(n, qs, lambda q: cache.get(q["question"]).astype(np.float32)) for n, qs in sets.items()}

    variants = {"as typed (current)": base}
    if not a.no_api:
        emb = Embedder(backend="param2")

        def b1(t):
            crops, _ = split_words(t)
            return f"{next(iter(crops))}: {t}" if len(crops) == 1 else t

        for label, fn in (("B1 crop: question", b1), ("B2 FARMER ASKED ABOUT", lambda t: "FARMER ASKED ABOUT " + t)):
            res = {}
            for n, qs in sets.items():
                texts = [fn(q["question"]) for q in qs]
                V = np.concatenate([embed_batch(emb, texts[i:i + 16]) for i in range(0, len(texts), 16)])
                res[n] = run(n, qs, lambda q, _V=V, _qs=qs: _V[_qs.index(q)])
                print(label, n, "done", flush=True)
            variants[label] = res

    def summary(res, key):
        t, h = res["test"], res["heldout"]
        return {"test_hits": sum(r[key] for r in t), "test_n": len(t),
                "heldout_hits": sum(r[key] for r in h), "heldout_n": len(h),
                "heldout_pct": round(100 * sum(r[key] for r in h) / len(h), 1)}

    def sep(res):
        tin = [r["top1"] for r in res["test"]]
        toos = [r["top1"] for r in res["oos"]]
        d = {"median_top1_test": round(statistics.median(tin), 4), "median_top1_oos": round(statistics.median(toos), 4)}
        if weak_cut is not None:
            d.update(test_below_weak=sum(x < weak_cut for x in tin), oos_above_weak=sum(x >= weak_cut for x in toos))
        return d

    def paired(x, y, key_x, key_y, name):
        w = sum(a[key_y] and not b[key_x] for a, b in zip(y[name], x[name]))
        l_ = sum(b[key_x] and not a[key_y] for a, b in zip(y[name], x[name]))
        return w, l_, sign_test(w, l_)

    rows, js = [], {"rrf_k": RRF_K, "weak_cut": weak_cut, "variants": {}}
    for label, res in variants.items():
        for key in (("meaning", "fusion") if label == "as typed (current)" else ("meaning",)):
            s = summary(res, key)
            name = f"{label} / {'meaning search (app)' if key == 'meaning' else 'A: rank fusion'}"
            gt = paired(base, res, "meaning", key, "test")
            gh = paired(base, res, "meaning", key, "heldout")
            dq = s["test_hits"] - summary(base, "meaning")["test_hits"]
            dp = s["heldout_pct"] - summary(base, "meaning")["heldout_pct"]
            sp = sep(res)
            oos_worse = key == "meaning" and weak_cut is not None and sp["oos_above_weak"] > sep(base)["oos_above_weak"]
            passes = dq >= MIN_GAIN_Q and dp >= MIN_GAIN_PP and not oos_worse
            js["variants"][name] = {**s, **sp, "test_win_loss_p": gt, "heldout_win_loss_p": gh, "meets_rule": passes}
            rows.append(f"| {name} | {s['test_hits']}/{s['test_n']} ({dq:+d}) | {gt[0]}/{gt[1]}, p={fmt_p(gt[2])} | "
                        f"{s['heldout_hits']}/{s['heldout_n']} = {s['heldout_pct']}% ({dp:+.1f}) | {gh[0]}/{gh[1]}, p={fmt_p(gh[2])} | "
                        + (f"{sp['median_top1_test']:.3f} / {sp['median_top1_oos']:.3f} | {sp.get('oos_above_weak', '-')}/{len(oos)} | "
                           if key == "meaning" else "same as current | same as current | ")
                        + ("yes" if passes else "no") + " |")
    wb = summary(base, "words")
    md = ["# Report-only experiments (17 Dec): rank fusion and query wording", "",
          "Nothing here is shipped: the app and `config.json` are unchanged. Generated by `scripts/experiments.py`; "
          "method, fixed rule and limits are in that file's header.", "",
          f"Hit = a right answer among the 3 shown (automatic proxy). Words-only baseline: test {wb['test_hits']}/{wb['test_n']}, "
          f"held-out {wb['heldout_hits']}/{wb['heldout_n']} = {wb['heldout_pct']}%.", "",
          "| Variant | Test hits@3 (change) | Test wins/losses vs current, sign test | Held-out hits@3 (change) | "
          "Held-out wins/losses, sign test | Median top-1: test / off-topic | Off-topic above weak cut-off | Meets rule |",
          "|---|---|---|---|---|---|---|---|"] + rows + ["",
          f"Rule (fixed before the run): gain >= {MIN_GAIN_Q} test questions AND >= {MIN_GAIN_PP:.0f} points held-out, "
          "and no more off-topic questions above the weak cut-off. Rank fusion does not change the top-1 cosine, "
          "so it leaves the \"not sure\" decision as it is.",
          "B1 changed only questions where the word rules found exactly one crop: "
          + ", ".join(f"{n} {sum(len(split_words(q['question'])[0]) == 1 for q in qs)}/{len(qs)}" for n, qs in sets.items())
          + ". On the test questions the rule-found crop was never different from the expected crop.",
          "B1 caution: the automatic hit rule itself checks the crop, and B1 pushes results toward the named crop, "
          "so part of its gain on this proxy is built in. Its higher scores would also need new cut-offs.",
          "Wins/losses count questions where only one of the two found a right answer; p is a two-sided exact sign test "
          "(small samples: p above 0.05 means the difference may be chance).",
          "Limits: proxies, not human judgements; the 84 test questions were also used to choose the field and cut-offs; "
          "held-out questions are Latin-script KCC questions, not farmer-typed Marathi/Hindi."]
    (ROOT / "reports" / "experiments.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    (ROOT / "reports" / "experiments.json").write_text(json.dumps(js, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()

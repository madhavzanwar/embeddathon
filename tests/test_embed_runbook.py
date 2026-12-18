"""API-day tooling: resumable embedding, corpus slices, fingerprint checks. Stand-in only (no API), tmp dirs."""
import json

import numpy as np
import pytest

import app.param2 as P
from app.search import corpus_fingerprint, load_index, load_vectors
from scripts import embed_corpus as E


@pytest.fixture()
def corpus(tmp_path, monkeypatch):
    monkeypatch.setattr(P, "LOG_PATH", tmp_path / "calls.jsonl")
    rows = [{"id": f"r{i}", "embed_text": f"Crop{i % 3}: question number {i} about pest {i}", "embed_text_q": f"question {i}",
             "question": f"q{i}", "answer": "a", "answer_lang": ["mr", "hi", "en"][i % 3]} for i in range(50)]
    p = tmp_path / "corpus.jsonl"
    p.write_text("".join(json.dumps(r) + "\n" for r in rows))
    return p, rows


def run(p, out, *extra):
    return E.main(["--backend", "hash_standin", "--corpus", str(p), "--out", str(out), "--batch", "4", "--save-every", "2", *extra])


def test_full_run_writes_fingerprinted_meta(corpus, tmp_path):
    p, rows = corpus
    assert run(p, tmp_path / "v") == 0
    meta = json.loads((tmp_path / "v" / "vectors_meta.json").read_text())
    assert meta["count"] == 50 and meta["embedded_field"] == "embed_text"
    assert meta["corpus_fingerprint"] == corpus_fingerprint(rows, "embed_text")
    assert not (tmp_path / "v" / "partial").exists()
    c, v, _ = load_index(tmp_path / "v", p)
    assert len(c) == len(v) == 50


def test_failure_midway_keeps_progress_and_resume_matches_clean_run(corpus, tmp_path, monkeypatch):
    p, _ = corpus
    real, calls = P.Embedder.embed, {"n": 0}

    def flaky(self, texts, kind):
        calls["n"] += 1
        if calls["n"] == 6:
            raise P.ApiUnavailable("simulated outage")
        return real(self, texts, kind)
    monkeypatch.setattr(P.Embedder, "embed", flaky)
    with pytest.raises(P.ApiUnavailable):
        run(p, tmp_path / "v")
    saved = sum(len(np.load(c)) for c in (tmp_path / "v" / "partial").glob("chunk_*.npy"))
    assert saved == 20                                  # 5 good batches x 4 texts: nothing paid for is lost
    monkeypatch.setattr(P.Embedder, "embed", real)
    assert run(p, tmp_path / "v") == 0
    assert run(p, tmp_path / "clean") == 0
    a = load_vectors(tmp_path / "v")[0]; b = load_vectors(tmp_path / "clean")[0]
    assert np.array_equal(a, b)


def test_resume_refused_when_settings_differ(corpus, tmp_path, monkeypatch):
    p, _ = corpus
    assert run(p, tmp_path / "v", "--max-minutes", "0") == 3          # stops at once, state written
    assert run(p, tmp_path / "v", "--field", "embed_text_q") == 2       # different field: refuse


def _interrupt_after(monkeypatch, n_calls):
    real, calls = P.Embedder.embed, {"n": 0}
    def flaky(self, texts, kind):
        calls["n"] += 1
        if calls["n"] > n_calls:
            raise P.ApiUnavailable("simulated outage")
        return real(self, texts, kind)
    monkeypatch.setattr(P.Embedder, "embed", flaky)
    return real


@pytest.mark.parametrize("new_limit", ["40", "12"])
def test_resume_survives_a_new_limit(corpus, tmp_path, monkeypatch, new_limit):
    """A re-plan (new time budget) changes --limit; paid progress must be reused, not refused."""
    p, _ = corpus
    real = _interrupt_after(monkeypatch, 4)                              # 4 batches x 4 = 16 saved
    with pytest.raises(P.ApiUnavailable):
        run(p, tmp_path / "v", "--limit", "30")
    monkeypatch.setattr(P.Embedder, "embed", real)
    assert run(p, tmp_path / "v", "--limit", new_limit) == 0
    assert run(p, tmp_path / "clean", "--limit", new_limit) == 0
    assert np.array_equal(load_vectors(tmp_path / "v")[0], load_vectors(tmp_path / "clean")[0])
    assert load_index(tmp_path / "v", p)[2]["count"] == int(new_limit)


def test_resume_refused_when_corpus_changed(corpus, tmp_path, monkeypatch):
    p, rows = corpus
    real = _interrupt_after(monkeypatch, 4)
    with pytest.raises(P.ApiUnavailable):
        run(p, tmp_path / "v")
    monkeypatch.setattr(P.Embedder, "embed", real)
    rows[40]["embed_text"] = "changed later in the file"                # even beyond the saved part
    p.write_text("".join(json.dumps(r) + "\n" for r in rows))
    assert run(p, tmp_path / "v") == 2


def test_limit_slice_and_load_index_cuts_corpus(corpus, tmp_path):
    p, rows = corpus
    assert run(p, tmp_path / "v", "--limit", "21") == 0
    c, v, meta = load_index(tmp_path / "v", p)
    assert len(c) == 21 and [r["id"] for r in c] == [r["id"] for r in rows[:21]] and meta["corpus_records_total"] == 50


def test_load_index_refuses_changed_corpus(corpus, tmp_path):
    p, rows = corpus
    assert run(p, tmp_path / "v") == 0
    rows[3]["embed_text"] = "changed"
    p.write_text("".join(json.dumps(r) + "\n" for r in rows))
    with pytest.raises(ValueError, match="different corpus"):
        load_index(tmp_path / "v", p)


def test_load_index_old_meta_without_fingerprint_must_cover_all(corpus, tmp_path):
    p, _ = corpus
    d = tmp_path / "old"; d.mkdir()
    np.save(d / "vectors.npy", np.ones((10, 4), dtype=np.float16))
    (d / "vectors_meta.json").write_text(json.dumps({"backend": "hash_standin", "count": 10}))
    with pytest.raises(ValueError, match="whole corpus"):
        load_index(d, p)


# ---- runbook decisions (no subprocesses)
from argparse import Namespace

from scripts import api_day as A
from scripts.compare_fields import decide


@pytest.mark.parametrize("hits,winner", [({"embed_text": 40, "embed_text_q": 43}, "embed_text_q"),
                                         ({"embed_text": 40, "embed_text_q": 42}, "embed_text"),
                                         ({"embed_text": 45, "embed_text_q": 40}, "embed_text"),
                                         ({"embed_text": 40, "embed_text_q": 40}, "embed_text"),
                                         ({"embed_text": 40, "embed_text_q": 41, "embed_text_qa": 50}, "embed_text_qa"),
                                         ({"embed_text": 40, "embed_text_q": 44, "embed_text_qa": 44}, "embed_text_q"),
                                         ({"embed_text": 40, "embed_text_q": 30, "embed_text_qa": 42}, "embed_text")])
def test_field_rule(hits, winner):
    assert decide(hits)[0] == winner


def runner(**kw):
    a = Namespace(rehearsal=True, from_step=None, budget_hours=2.0, skip_compare=False, yes=True, status=False,
                  corpus_budget=1000.0, compare_records=None)
    for k, v in kw.items():
        setattr(a, k, v)
    r = A.Run(a)
    r.state = {}
    return r


def _corpus_count_and_est(r):
    total = sum(1 for _ in open(A.ROOT / "data" / "corpus.jsonl", encoding="utf-8"))
    return total


def test_plan_fits_budget_and_keeps_language_balance():
    total = _corpus_count_and_est(None)
    r = runner(budget_hours=0.5)
    r.state["probe"] = {"best_texts_per_s": 10.0}          # 70% of 10/s x 1800 s = 12,600 -> multiple of 3
    p = r.plan()
    assert p["limit"] == 12600 and p["limit"] % 3 == 0 and p["of"] == total
    r.state["probe"] = {"best_texts_per_s": 1000.0}
    assert r.plan()["limit"] == total - (total % 3)           # never more than the corpus


def test_plan_refuses_tiny_corpus():
    r = runner(budget_hours=0.1)
    r.state["probe"] = {"best_texts_per_s": 2.0}
    with pytest.raises(A.Stop, match="raise --budget-hours"):
        r.plan()


def test_plan_respects_the_cost_budget():
    """API credits: the corpus may only use --corpus-budget (16 Dec: about 85 credits for 45k, ~100 for 50.4k)."""
    r = runner(corpus_budget=40.0)
    r.state["probe"] = {"best_texts_per_s": 1000.0}
    p = r.plan()
    assert p["limited_by"] == "cost" and p["est_cost"] <= 40.0 and p["limit"] % 3 == 0 and 15000 < p["limit"] < 30000
    assert p["max_cost"] == 40.0
    full = runner(corpus_budget=1000.0)
    full.state["probe"] = {"best_texts_per_s": 1000.0}
    assert 75 < full.plan()["est_cost"] < 150                 # whole corpus, with the 5% margin


def test_embedding_stops_at_the_cost_cap_and_remembers_it_across_runs(corpus, tmp_path, monkeypatch):
    p, _ = corpus
    real = P.Embedder.embed
    def paid(self, texts, kind):
        out = real(self, texts, kind)
        self.last_info = {"cost": 1.0}                       # 1 credit per batch of 4
        return out
    monkeypatch.setattr(P.Embedder, "embed", paid)
    assert run(p, tmp_path / "v", "--max-cost", "3") == 3          # 3 batches, then stop
    st = json.loads((tmp_path / "v" / "partial" / "state.json").read_text())
    assert st["cost_so_far"] == 3.0
    assert run(p, tmp_path / "v", "--max-cost", "3") == 3          # a resume does not get a fresh allowance
    assert run(p, tmp_path / "v", "--max-cost", "100") == 0
    meta = json.loads((tmp_path / "v" / "vectors_meta.json").read_text())
    assert meta["api_cost"] == 13.0 and meta["count"] == 50       # ceil(50/4) = 13 batches paid in total


def test_batch_capped_and_defaulted():
    r = runner()
    assert r.batch() == 32
    r.state["probe"] = {"max_ok_batch": 256}
    assert r.batch() == 128
    r.state["probe"] = {"max_ok_batch": 8}
    assert r.batch() == 8


def test_real_run_refuses_unimplemented_adapter():
    import re
    from pathlib import Path
    src = re.sub(r'""".*?"""', "", (Path(A.ROOT) / "app" / "param2.py").read_text(), flags=re.S)
    if "TODO(API-FORMAT)" not in src:
        pytest.skip("real adapter implemented")
    r = runner(rehearsal=False)
    with pytest.raises(A.Stop, match="TODO\\(API-FORMAT\\)"):
        r.preflight()


def test_real_run_never_uses_standin_env():
    r = runner(rehearsal=False)
    assert r.env["EMBED_BACKEND"] == "param2" and "rehearsal" not in str(r.vec)


def test_read_env_key(tmp_path):
    p = tmp_path / ".env"
    p.write_text('# comment\nOTHER=1\nexport BHARATGEN_API_KEY="abc123"\n')
    assert A.read_env_key(p) == "abc123"
    assert A.read_env_key(tmp_path / "missing") == ""
    p.write_text("BHARATGEN_API_KEY=\n")
    assert A.read_env_key(p) == ""


# ---- sharded vector files (GitHub refuses files over 100 MB)
def test_save_vectors_shards_and_reloads(tmp_path, monkeypatch):
    import app.search as S
    monkeypatch.setattr(S, "SHARD_MAX_BYTES", 8 * 2 * 3)          # 3 rows of dim 8 float16 per shard
    vec = np.random.default_rng(0).normal(size=(10, 8)).astype(np.float16)
    (tmp_path / "vectors.npy").write_bytes(b"stale")                # an old single file must not survive
    (tmp_path / "vectors_009.npy").write_bytes(b"stale")
    names = S.save_vectors(tmp_path, vec, {"backend": "hash_standin", "count": 10})
    assert names == ["vectors_000.npy", "vectors_001.npy", "vectors_002.npy", "vectors_003.npy"]
    assert not (tmp_path / "vectors.npy").exists() and not (tmp_path / "vectors_009.npy").exists()
    meta = json.loads((tmp_path / "vectors_meta.json").read_text())
    assert np.array_equal(S.read_vector_files(tmp_path, meta), vec)


def test_real_size_shards_stay_under_github_limits(tmp_path):
    from app.search import SHARD_MAX_BYTES, save_vectors
    vec = np.zeros((45_000, 2048), dtype=np.float16)                # worst case: long vectors, 184 MB in total
    vec[:, 0] = 1
    names = save_vectors(tmp_path, vec, {"backend": "x", "count": 45_000})
    sizes = [(tmp_path / n).stat().st_size for n in names]
    assert len(names) == 5 and max(sizes) < 50_000_000 and max(sizes) <= SHARD_MAX_BYTES + 200


def test_load_vectors_reads_old_single_file(tmp_path):
    np.save(tmp_path / "vectors.npy", np.ones((3, 4), dtype=np.float16))
    (tmp_path / "vectors_meta.json").write_text(json.dumps({"backend": "x", "count": 3}))
    assert load_vectors(tmp_path)[0].shape == (3, 4)

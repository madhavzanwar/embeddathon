"""Validation of the USP 1 evaluation harness against hand-computed answers."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from app.textutil import STOPWORDS
from scripts.evalcore import answerable_count, evaluate_questions, jaccard, script_of_query, weak_match

ROOT = Path(__file__).resolve().parent.parent


def rec(i, crop, q, a, lang="en"):
    return {"id": i, "crop": crop, "question": q, "answer": a, "answer_lang": lang, "score": 0.0}


CHICKPEA_Q = {"id": "t1", "lang": "en", "question": "pod borer in gram", "expect_crops": ["Bengal Gram (Gram/Chick Pea/Kabuli/Chana)"],
              "expect_terms": ["pod borer"]}


# ---------------------------------------------------------------- rules
def test_script_classification():
    assert script_of_query({"lang": "mr", "question": "कापसावरील बोंडअळी"}) == "devanagari"
    assert script_of_query({"lang": "mr", "question": "kapus var bondali"}) == "romanised"
    assert script_of_query({"lang": "hi", "question": "gehu me ratua 2 ml"}) == "romanised"
    assert script_of_query({"lang": "en", "question": "pink bollworm in cotton"}) == "english"


@pytest.mark.parametrize("lang,question,expected", [
    ("ta", "நெல் பயிரில் தண்டு துளைப்பான் பூச்சியை எவ்வாறு கட்டுப்படுத்துவது", "tamil"),
    ("gu", "કપાસમાં ગુલાબી ઈયળના નિયંત્રણ માટે શું કરવું જોઈએ", "gujarati"),
    ("pa", "ਨਰਮੇ ਵਿੱਚ ਗੁਲਾਬੀ ਸੁੰਡੀ ਦੀ ਰੋਕਥਾਮ ਕਿਵੇਂ ਕਰੀਏ", "gurmukhi"),
    ("te", "వరి పంటలో సుడి దోమ నివారణకు ఏ మందు పిచికారీ చేయాలి", "telugu"),
    ("or", "ଧାନ ଫସଲରେ କାଣ୍ଡବିନ୍ଧା ପୋକ ଦମନ ପାଇଁ କଣ ସିଞ୍ଚନ କରିବେ", "odia"),
    ("bn", "ধানের মাজরা পোকা দমনে কোন কীটনাশক স্প্রে করব", "bengali"),
])
def test_script_classification_multilingual(lang, question, expected):
    assert script_of_query({"lang": lang, "question": question}) == expected


def test_weak_match_uses_exact_crop_labels():
    # regression: substring "gram" used to accept pigeon pea / moong records for a chickpea question
    assert not weak_match(rec("x", "Pigeon pea (red gram/arhar/tur)", "pod borer", "spray"), CHICKPEA_Q)
    assert not weak_match(rec("x", "Green Gram (Moong Bean/ Moong)", "pod borer", "spray"), CHICKPEA_Q)
    assert weak_match(rec("x", "Bengal Gram (Gram/Chick Pea/Kabuli/Chana)", "pod borer attack", "spray"), CHICKPEA_Q)
    assert not weak_match(rec("x", "Bengal Gram (Gram/Chick Pea/Kabuli/Chana)", "wilt", "spray"), CHICKPEA_Q)


def test_jaccard():
    assert jaccard({"a", "b"}, {"b", "c"}) == pytest.approx(1 / 3) and jaccard(set(), set()) == 0.0


def test_stopwords_contain_no_farming_terms():
    domain = """cotton paddy wheat onion gram tur pest disease spray fertilizer urea npk seed variety wilt blight
    rust thrips aphid borer caterpillar control dose water soil yellow leaf fruit flower root rot virus
    कापूस कांदा गहू हरभरा तूर अळी रोग फवारणी खत बियाणे वाण करपा पाणी पीक नियंत्रण उपाय
    कपास धान गेहूं चना प्याज कीट रोग छिड़काव खाद बीज किस्म पत्ती फल फूल पानी फसल नियंत्रण इलाज उपचार
    kapus kanda gahu harbhara ali rog favarni khad gehu dhan sundi keet ilaj niyantran""".split()
    assert not (set(domain) & STOPWORDS), set(domain) & STOPWORDS


# ---------------------------------------------------------------- aggregation, hand-computed
CORPUS = [rec("r1", "Bengal Gram (Gram/Chick Pea/Kabuli/Chana)", "pod borer in chickpea", "spray emamectin"),
          rec("r2", "Wheat", "yellow rust", "spray propiconazole"),
          rec("r3", "Cotton (Kapas)", "pink bollworm", "spray profenofos")]
Q_WHEAT = {"id": "t2", "lang": "en", "question": "rust in wheat", "expect_crops": ["Wheat"], "expect_terms": ["rust"]}
Q_NONE = {"id": "t3", "lang": "en", "question": "banana wilt", "expect_crops": ["Banana"], "expect_terms": ["wilt"]}
Q_COTTON = {"id": "t4", "lang": "mr", "question": "कापूस बोंडअळी", "expect_crops": ["Cotton (Kapas)"], "expect_terms": ["bollworm"]}


def test_answerable_count():
    assert answerable_count(CHICKPEA_Q, CORPUS) == 1 and answerable_count(Q_NONE, CORPUS) == 0


def test_evaluate_questions_counts_exactly():
    by_id = {r["id"]: r for r in CORPUS}
    words = {"pod borer in gram": ["r3", "r1"], "rust in wheat": ["r2"], "कापूस बोंडअळी": ["r3"]}
    meaning = {"pod borer in gram": ["r1"], "rust in wheat": ["r1", "r3"], "कापूस बोंडअळी": ["r3", "r1"]}
    wf = lambda t, L: [by_id[i] for i in words[t]]
    mf = lambda t, L: {"results": [by_id[i] for i in meaning[t]], "top1": 0.5}
    cells, fails, rows, top1, lat = evaluate_questions([CHICKPEA_Q, Q_WHEAT, Q_NONE, Q_COTTON], CORPUS, wf, mf)
    en = cells[("en", "english")]
    # chickpea: words hit at rank 2, meaning hit at rank 1; wheat: words hit at 1, meaning misses; banana: unanswerable
    assert (en["n"], en["answerable"], en["unanswerable"]) == (3, 2, 1)
    assert (en["words_h1"], en["words_h3"], en["meaning_h1"], en["meaning_h3"]) == (1, 2, 1, 1)
    assert (en["meaning_only"], en["words_only"]) == (0, 1)
    mr = cells[("mr", "devanagari")]
    assert (mr["answerable"], mr["words_h1"], mr["meaning_h1"]) == (1, 1, 1)
    assert any("unanswerable" in m for _, _, m in fails) and any("meaning: no weak match" in m and "t2" == i for i, _, m in fails)
    assert len(top1) == 3 and len(rows) == 2 + 1 + 2 + 1 + 1 + 2


def test_api_error_is_counted_not_scored():
    class Boom(Exception):
        pass

    def mf(t, L):
        raise Boom()
    cells, fails, *_ = evaluate_questions([Q_WHEAT], CORPUS, lambda t, L: [CORPUS[1]], mf, (Boom,))
    g = cells[("en", "english")]
    assert g["api_error"] == 1 and g["words_h3"] == 0 and any("API error" in m for _, _, m in fails)


# ---------------------------------------------------------------- the question files themselves
@pytest.mark.parametrize("path,expected_script", [("eval/questions_draft.jsonl", None), ("eval/questions_romanised_draft.jsonl", "romanised")])
def test_question_files_valid(path, expected_script):
    qs = [json.loads(l) for l in open(ROOT / path, encoding="utf-8")]
    assert len({q["id"] for q in qs}) == len(qs)
    for q in qs:
        assert q["lang"] in ("mr", "hi", "en") and q["expect_crops"] and q["expect_terms"]
        want = expected_script or ("english" if q["lang"] == "en" else "devanagari")
        assert script_of_query(q) == want, q


MULTILINGUAL_SCRIPTS = {
    "ta": "tamil",
    "gu": "gujarati",
    "pa": "gurmukhi",
    "te": "telugu",
    "or": "odia",
    "bn": "bengali",
}


def test_multilingual_question_and_oos_files_valid():
    qs = [json.loads(l) for l in open(ROOT / "eval/questions_multilingual_draft.jsonl", encoding="utf-8") if l.strip()]
    assert qs and len({q["id"] for q in qs}) == len(qs)
    assert {q["lang"] for q in qs} == set(MULTILINGUAL_SCRIPTS)
    for q in qs:
        assert q["expect_crops"] and q["expect_terms"]
        assert script_of_query(q) == MULTILINGUAL_SCRIPTS[q["lang"]], q

    oos = [json.loads(l) for l in open(ROOT / "eval/oos_multilingual_draft.jsonl", encoding="utf-8") if l.strip()]
    assert oos and len({q["id"] for q in oos}) == len(oos)
    assert {q["lang"] for q in oos} == set(MULTILINGUAL_SCRIPTS)
    for q in oos:
        assert q["question"].strip()
        assert script_of_query(q) == MULTILINGUAL_SCRIPTS[q["lang"]], q


# ---------------------------------------------------------------- end to end on a fixture
def test_evaluate_script_end_to_end(tmp_path):
    from app.param2 import Embedder
    corpus = [dict(r, embed_text=f"{r['crop']}: {r['question']}", district="D", state="S", date="2020-01-01") for r in CORPUS]
    (tmp_path / "corpus.jsonl").write_text("".join(json.dumps(r) + "\n" for r in corpus))
    vec = Embedder(backend="hash_standin").embed([r["embed_text"] for r in corpus], kind="document")
    vd = tmp_path / "vec"
    vd.mkdir()
    np.save(vd / "vectors.npy", vec.astype(np.float16))
    (vd / "vectors_meta.json").write_text(json.dumps({"backend": "hash_standin", "model": "stand-in", "dim": 256, "count": 3, "created": "test"}))
    qf = tmp_path / "q.jsonl"
    qf.write_text(json.dumps({"id": "e1", "lang": "en", "question": "yellow rust", "expect_crops": ["Wheat"], "expect_terms": ["rust"]}) + "\n")
    (tmp_path / "oos.jsonl").write_text(json.dumps({"id": "o1", "lang": "en", "question": "cricket score"}) + "\n")
    (tmp_path / "held.jsonl").write_text(json.dumps(dict(corpus[2], id="h1")) + "\n")
    out = tmp_path / "out"
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "evaluate.py"), "--vectors-dir", str(vd), "--corpus", str(tmp_path / "corpus.jsonl"),
                        "--questions", str(qf), "--oos", str(tmp_path / "oos.jsonl"), "--heldout", str(tmp_path / "held.jsonl"), "--out-dir", str(out)],
                       capture_output=True, text=True, cwd=ROOT, env={"MODEL_CALL_LOG": str(tmp_path / "calls.jsonl"), "PATH": "/usr/bin:/bin"})
    assert r.returncode == 0, r.stderr
    rep = (out / "EVAL_STANDIN.md").read_text()
    assert "STAND-IN RESULTS: NOT Param 2" in rep
    assert "| en | english | 1 | 1 | 100% | 100% | 100% | 100% | 0 | 0 |" in rep
    assert (out / "manual_review.csv").read_text().count("\n") == 1 + 1 + 3   # header + 1 word hit (only r2 shares words) + 3 meaning rows (always top 3)


def test_evaluate_script_multilingual_multi_file_args(tmp_path):
    from app.param2 import Embedder
    corpus = [
        dict(rec("r1", "Wheat", "yellow rust", "spray propiconazole", lang="en"), embed_text="Wheat: yellow rust", district="D", state="S", date="2020-01-01"),
        dict(rec("r2", "Paddy (Dhan)", "paddy stem borer", "நெல் தண்டு துளைப்பான் மருந்து", lang="ta"), embed_text="Paddy (Dhan): paddy stem borer", district="D", state="TAMILNADU", date="2021-01-01"),
        dict(rec("r3", "Cotton (Kapas)", "pink bollworm", "કપાસમાં ગુલાબી ઈયળ માટે દવા", lang="gu"), embed_text="Cotton (Kapas): pink bollworm", district="D", state="GUJARAT", date="2021-01-01"),
    ]
    (tmp_path / "corpus.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in corpus), encoding="utf-8")
    vec = Embedder(backend="hash_standin").embed([r["embed_text"] for r in corpus], kind="document")
    vd = tmp_path / "vec"
    vd.mkdir()
    np.save(vd / "vectors.npy", vec.astype(np.float16))
    (vd / "vectors_meta.json").write_text(json.dumps({"backend": "hash_standin", "model": "stand-in", "dim": 256, "count": 3, "created": "test"}))
    q1 = tmp_path / "q1.jsonl"
    q2 = tmp_path / "q2.jsonl"
    q1.write_text(json.dumps({"id": "e1", "lang": "en", "question": "yellow rust", "expect_crops": ["Wheat"], "expect_terms": ["rust"]}) + "\n", encoding="utf-8")
    q2.write_text(json.dumps({"id": "t1", "lang": "ta", "question": "நெல் தண்டு துளைப்பான்", "expect_crops": ["Paddy (Dhan)"], "expect_terms": ["தண்டு துளைப்பான்"]}, ensure_ascii=False) + "\n", encoding="utf-8")
    o1 = tmp_path / "o1.jsonl"
    o2 = tmp_path / "o2.jsonl"
    o1.write_text(json.dumps({"id": "o1", "lang": "en", "question": "cricket score"}) + "\n", encoding="utf-8")
    o2.write_text(json.dumps({"id": "o2", "lang": "ta", "question": "ரயில் டிக்கெட்"}, ensure_ascii=False) + "\n", encoding="utf-8")
    h1 = tmp_path / "h1.jsonl"
    h2 = tmp_path / "h2.jsonl"
    h1.write_text(json.dumps(dict(corpus[1], id="ht1"), ensure_ascii=False) + "\n", encoding="utf-8")
    h2.write_text(json.dumps(dict(corpus[2], id="hg1"), ensure_ascii=False) + "\n", encoding="utf-8")
    out = tmp_path / "out"
    r = subprocess.run([
        sys.executable, str(ROOT / "scripts" / "evaluate.py"),
        "--vectors-dir", str(vd), "--corpus", str(tmp_path / "corpus.jsonl"),
        "--questions", str(q1), str(q2), "--oos", str(o1), str(o2), "--heldout", str(h1), str(h2),
        "--out-dir", str(out),
    ], capture_output=True, text=True, cwd=ROOT, env={"MODEL_CALL_LOG": str(tmp_path / "calls.jsonl"), "PATH": "/usr/bin:/bin"})
    assert r.returncode == 0, r.stderr
    rep = (out / "EVAL_STANDIN.md").read_text(encoding="utf-8")
    assert "| en | english | 1 | 1 |" in rep
    assert "| ta | tamil | 1 | 1 |" in rep
    assert rep.index("| en | english |") < rep.index("| ta | tamil |")
    assert "| ta | 1 |" in rep and "| gu | 1 |" in rep
    assert rep.index("| ta | 1 |") < rep.index("| gu | 1 |")

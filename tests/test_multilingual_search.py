"""Unit tests for multilingual (gu, pa, ta, te, or, bn + mr, hi, en) agricultural guard,
crop prefixing, Indic word splitting / closest fallback, BM25 word_search, and make_prepared.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from app import param2 as P
from app.bm25 import BM25
from app.query_cache import QueryCache, key, looks_agricultural, split_words
from app.search import Searcher, query_text
from scripts import make_prepared as MP

ROOT = Path(__file__).resolve().parents[1]
CFG_PREFIX_ON = {**P.CONFIG, "query_crop_prefix": True}
CFG_PREFIX_OFF = {**P.CONFIG, "query_crop_prefix": False}


def test_looks_agricultural_all_nine_languages():
    # Genuine farming queries both with crops and with non-crop farm terms across all 9 languages
    samples = [
        ("mr", "कापसावरील गुलाबी बोंडअळी नियंत्रण कसे करावे"),
        ("mr", "खत आणि सिंचन व्यवस्थापन कसे करावे"),
        ("hi", "गेहूं में पीला रतुआ रोग का उपचार"),
        ("hi", "फसल के लिए जैविक खाद और उर्वरक की मात्रा"),
        ("en", "pink bollworm control in cotton"),
        ("en", "soil irrigation and fertilizer management"),
        ("ta", "நெல் பயிரில் தண்டு துளைப்பான் கட்டுப்பாடு"),
        ("ta", "பயிர் மண் மற்றும் உரம் மேலாண்மை"),
        ("gu", "કપાસમાં ગુલાબી ઇયળ નિયંત્રણ"),
        ("gu", "ખેતી માટે ખાતર અને સિંચાઈ વ્યવસ્થાપન"),
        ("pa", "ਕਣਕ ਵਿੱਚ ਪੀਲੀ ਕੁੰਗੀ ਦੀ ਰੋਕਥਾਮ"),
        ("pa", "ਫ਼ਸਲ ਲਈ ਖਾਦ ਅਤੇ ਸਿੰਚਾਈ ਪ੍ਰਬੰਧ"),
        ("te", "వరి పంటలో కాండం తొలుచు పురుగు నివారణ"),
        ("te", "పంటకు ఎరువులు మరియు నీటిపారుదల యాజమాన్యం"),
        ("or", "ଧାନ ଫସଲରେ କାଣ୍ଡବିନ୍ଧା ପୋକ ନିୟନ୍ତ୍ରଣ"),
        ("or", "ଫସଲ ପାଇଁ ସାର ଓ ଜଳସେଚନ ପରିଚାଳନା"),
        ("bn", "ধানের মাজরা পোকা দমনে কীটনাশক স্প্রে"),
        ("bn", "ফসলের মাটি ও সার এবং সেচ ব্যবস্থাপনা"),
    ]
    for lang, q in samples:
        assert looks_agricultural(q), f"Expected agricultural=True for [{lang}] {q!r}"

    # All 140 multilingual draft evaluation questions must pass looks_agricultural
    eval_rows = [
        json.loads(line)
        for line in (ROOT / "eval" / "questions_multilingual_draft.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    assert len(eval_rows) == 140
    for r in eval_rows:
        assert looks_agricultural(r["question"]), f"Missed {r['id']} ({r['lang']}): {r['question']}"


def test_looks_agricultural_rejects_multilingual_oos_and_offtopic():
    oos_rows = [
        json.loads(line)
        for line in (ROOT / "eval" / "oos_multilingual_draft.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    assert len(oos_rows) == 12
    for r in oos_rows:
        assert not looks_agricultural(r["question"]), f"False positive on {r['id']} ({r['lang']}): {r['question']}"

    offtopic = [
        "what is the cricket score today",
        "how to book a train ticket online",
        "mobile recharge plan offer",
        "paneer butter masala recipe",
        "પાણીપુરી બનાવવાની રીત",
        "ખમણ ઢોકળા રેસીપી",
        "પંજાબી શાહી પનીર કેવી રીતે બનાવવું",
        "ਪਨੀਰ ਦੀ ਸਬਜ਼ੀ ਕਿਵੇਂ ਬਣਾਈਏ",
        "இட்லி சாம்பார் செய்வது எப்படி",
        "బిర్యానీ వంటకం ఎలా చేయాలి",
        "ପନିର ତରକାରୀ କେମିତି ରାନ୍ଧିବେ",
        "পানিরের তরকারি কীভাবে রান্না করব",
        "বিরিয়ানি রান্নার রেসিপি",
    ]
    for q in offtopic:
        assert not looks_agricultural(q), f"False positive on off-topic query: {q!r}"


@pytest.mark.parametrize(
    "query,expected_crop",
    [
        ("நெல் பயிரில் பூச்சி கட்டுப்பாடு", "Paddy (Dhan)"),
        ("நெல்லுக்கு உரம் எப்போது இட வேண்டும்", "Paddy (Dhan)"),
        ("કપાસમાં ગુલાબી ઇયળ નિયંત્રણ", "Cotton (Kapas)"),
        ("મગમાં કઈ દવા છાંટવી", "Green Gram (Moong Bean/ Moong)"),
        ("ઘઉંમાં ગેરુ રોગ નિયંત્રણ", "Wheat"),
        ("ਕਣਕ ਵਿੱਚ ਪੀਲੀ ਕੁੰਗੀ", "Wheat"),
        ("వరిలో కాండం తొలుచు పురుగు", "Paddy (Dhan)"),
        ("ଧାନରେ ପୋକ ନିୟନ୍ତ୍ରଣ", "Paddy (Dhan)"),
        ("ধানের মাজরা পোকা দমন", "Paddy (Dhan)"),
        ("গমে কী সার দিতে হবে", "Wheat"),
        ("আমে পোকা দমন", "Mango"),
    ],
)
def test_query_text_single_crop_prefix_multilingual(query, expected_crop):
    out = query_text(query, CFG_PREFIX_ON)
    assert out == f"{expected_crop}: {query}"
    assert query_text(query, CFG_PREFIX_OFF) == query


def test_query_text_multi_crop_and_non_crop_unchanged():
    # Two crops named -> must NOT prefix
    q_two = "ઘઉં અને ડુંગળી માટે ખાતર"
    assert query_text(q_two, CFG_PREFIX_ON) == q_two

    # No crop named -> must NOT prefix
    q_none = "ક્રિકેટ મેચનો સ્કોર શું છે"
    assert query_text(q_none, CFG_PREFIX_ON) == q_none


def test_split_words_isolates_indic_problem_words_and_closest():
    cases = [
        ("કપાસમાં મોલોમશી માટે શું ઉપાય કરવો", "Cotton (Kapas)", "મોલોમશી", "ઉપાય"),
        ("ਕਣਕ ਵਿੱਚ ਕੁੰਗੀ ਦੀ ਰੋਕਥਾਮ ਕਿਵੇਂ ਕਰੀਏ", "Wheat", "ਕੁੰਗੀ", "ਕਰੀਏ"),
        ("நெல் பயிரில் அசுவினி கட்டுப்படுத்த என்ன மருந்து", "Paddy (Dhan)", "அசுவினி", "மருந்து"),
        ("వరి పంటలో బూడిద నివారణకు ఏ మందు", "Paddy (Dhan)", "బూడిద", "మందు"),
        ("ଧାନ ଫସଲରେ ଜଉପୋକ ନିୟନ୍ତ୍ରଣ ଉପାୟ କୁହନ୍ତୁ", "Paddy (Dhan)", "ଜଉପୋକ", "କୁହନ୍ତୁ"),
        ("ধানের ফসলে জাবপোকা দমনের উপায় কী", "Paddy (Dhan)", "জাবপোকা", "উপায়"),
    ]
    for q, expected_crop, expected_prob, generic_word in cases:
        crops, rest = split_words(q)
        assert crops == frozenset({expected_crop}), q
        assert expected_prob in rest, (q, rest)
        assert generic_word not in rest, (q, rest)

    rows = [
        {"key": key("કપાસમાં મોલોમશી માટે શું ઉપાય કરવો"), "question": "કપાસમાં મોલોમશી માટે શું ઉપાય કરવો", "lang": "gu", "source": "generated"},
        {"key": key("ડુંગળીમાં થ્રીપ્સ માટે શું ઉપાય કરવો"), "question": "ડુંગળીમાં થ્રીપ્સ માટે શું ઉપાય કરવો", "lang": "gu", "source": "generated"},
    ]
    qc = QueryCache(rows, np.eye(len(rows), 4, dtype=np.float32), {"created": "2026-12-18T00:00:00"})
    hit = qc.closest("કપાસ પર મોલોમશી નિયંત્રણ જણાવો", "gu")
    assert hit is not None and hit[0]["question"].startswith("કપાસમાં મોલોમશી")
    assert qc.closest("ટામેટા પર મોલોમશી નિયંત્રણ જણાવો", "gu") is None


def test_bm25_and_word_search_indic_answers():
    # Tiny TEST FIXTURE (invented rows with English embed_text and Indic answers, mirroring KCC structure).
    corpus = [
        {"id": "ta1", "crop": "Paddy (Dhan)", "question": "stem borer in paddy", "answer": "நெல் தண்டுத் துளைப்பான் கட்டுப்படுத்த கார்டாப் தெளிக்கவும்", "answer_lang": "ta", "embed_text": "Paddy (Dhan): stem borer in paddy"},
        {"id": "gu1", "crop": "Cotton (Kapas)", "question": "pink bollworm in cotton", "answer": "કપાસમાં ગુલાબી ઇયળ નિયંત્રણ માટે પ્રોફેનોફોસ છાંટવું", "answer_lang": "gu", "embed_text": "Cotton (Kapas): pink bollworm in cotton"},
        {"id": "pa1", "crop": "Wheat", "question": "yellow rust in wheat", "answer": "ਕਣਕ ਵਿੱਚ ਪੀਲੀ ਕੁੰਗੀ ਲਈ ਪ੍ਰੋਪੀਕੋਨਾਜ਼ੋਲ ਛਿੜਕਾਅ ਕਰੋ", "answer_lang": "pa", "embed_text": "Wheat: yellow rust in wheat"},
        {"id": "te1", "crop": "Chillies", "question": "thrips in chilli", "answer": "మిరపలో తామర పురుగు నివారణకు ఫిప్రోనిల్ పిచికారీ చేయాలి", "answer_lang": "te", "embed_text": "Chillies: thrips in chilli"},
        {"id": "or1", "crop": "Brinjal", "question": "shoot borer in brinjal", "answer": "ବାଇଗଣରେ ଫଳ ବିନ୍ଧା ପୋକ ନିୟନ୍ତ୍ରଣ ପାଇଁ ସ୍ପିନୋସାଡ ସିଞ୍ଚନ କରନ୍ତୁ", "answer_lang": "or", "embed_text": "Brinjal: shoot borer in brinjal"},
        {"id": "bn1", "crop": "Potato", "question": "late blight in potato", "answer": "আলুতে নাবি ধসা রোগ প্রতিরোধে ম্যানকোজেব স্প্রে করুন", "answer_lang": "bn", "embed_text": "Potato: late blight in potato"},
    ]
    emb = P.Embedder(backend="hash_standin")
    vec = emb.embed([r["embed_text"] for r in corpus], kind="document")
    cfg = {**P.CONFIG, "not_sure": {"min_top1_cosine": None, "min_margin_top1_top3": None}}
    searcher = Searcher(corpus, vec, {"backend": "hash_standin"}, emb, cfg)

    queries = [
        ("ta", "நெல் தண்டுத் துளைப்பான்", "ta1"),
        ("gu", "કપાસમાં ગુલાબી ઇયળ", "gu1"),
        ("pa", "ਕਣਕ ਪੀਲੀ ਕੁੰਗੀ", "pa1"),
        ("te", "మిరపలో తామర పురుగు", "te1"),
        ("or", "ବାଇଗଣରେ ଫଳ ବିନ୍ଧା ପୋକ", "or1"),
        ("bn", "আলুতে নাবি ধসা রোগ", "bn1"),
    ]
    for lang, q, want_id in queries:
        hits = searcher.word_search(q, lang, k=3)
        assert hits and hits[0]["id"] == want_id, f"word_search failed for [{lang}] {q!r}: {hits}"

        # Direct BM25 over Indic answer text also ranks the exact record first
        b = BM25([r["answer"] for r in corpus])
        bhits = b.search(q, k=3)
        assert bhits and corpus[bhits[0][0]]["id"] == want_id

    assert searcher.word_search("அந்தமான் கிரிக்கெட்", "ta") == []


def test_make_prepared_generates_multilingual_templates():
    pairs = [
        ("Cotton (Kapas)", "aphid", 25),
        ("Wheat", "fertilizer", 20),
        ("Paddy (Dhan)", "yellowing", 15),
    ]
    rows = MP.generate(pairs)
    forms = {r["form"] for r in rows}
    expected_forms = {"mr", "hi", "en", "mr_rom", "hi_rom", "gu", "pa", "ta", "te", "or", "bn"}
    assert forms == expected_forms
    for r in rows:
        assert r["question"].strip()
        assert "{c}" not in r["question"] and "{p}" not in r["question"]
        assert r["lang"] == MP.LANG_OF[r["form"]]

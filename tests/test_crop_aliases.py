"""Comprehensive tests for data/crop_name_aliases.json, app/static/crop_match.js, and search integration."""
import json
import subprocess
from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parent.parent
ALIASES_PATH = ROOT / "data" / "crop_name_aliases.json"
CORPUS_PATH = ROOT / "data" / "corpus.jsonl"
MATCH_JS = ROOT / "app" / "static" / "crop_match.js"


def _run_match(query: str, ui_lang: str = "en"):
    code = (
        "const fs = require('fs');\n"
        f"{MATCH_JS.read_text(encoding='utf-8')}\n"
        f"const doc = JSON.parse(fs.readFileSync({json.dumps(str(ALIASES_PATH))}, 'utf8'));\n"
        "const pats = buildAliasPatterns(doc);\n"
        f"console.log(JSON.stringify(matchCrops({json.dumps(query)}, pats, {json.dumps(ui_lang)})));\n"
    )
    res = subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


def test_single_crop_names_all_supported_scripts():
    expected_groups = [
        ("potato", ["potato", "बटाटा", "आलू", "aloo", "aaloo", "batata"]),
        ("onion", ["onion", "कांदा", "प्याज", "प्याज़", "pyaz", "pyaaz", "kanda"]),
        ("tomato", ["tomato", "टोमॅटो", "टमाटर", "tamatar"]),
        ("cotton", ["cotton", "कापूस", "कपास", "kapas"]),
        ("wheat", ["wheat", "गहू", "गेहूं", "gehu"]),
        ("paddy", ["paddy", "भात", "धान"]),
        ("brinjal", ["brinjal", "वांगी", "बैंगन", "baingan"]),
        ("soybean", ["soybean", "सोयाबीन"]),
        ("sugarcane", ["sugarcane", "ऊस", "गन्ना"]),
    ]
    for crop_id, inputs in expected_groups:
        for q in inputs:
            hits = _run_match(q, "mr" if q == "ऊस" else "en")
            assert [h["crop"]["crop_id"] for h in hits] == [crop_id], f"{q!r} -> {hits}"
            chip_keys = [(c["language_code"], c["name"].lower()) for c in hits[0]["chips"]]
            assert len(chip_keys) == len(set(chip_keys)), f"Duplicate chips on {q!r}"


def test_realistic_agricultural_sentences():
    sentences = [
        ("How to control pests in potato?", "en", ["potato"]),
        ("Yellow leaves appearing in potato crop.", "en", ["potato"]),
        ("Which fertilizer should I use for cotton?", "en", ["cotton"]),
        ("How to control onion blight?", "en", ["onion"]),
        ("What is the treatment for tomato leaf curl?", "en", ["tomato"]),
        ("कापसावर गुलाबी बोंडअळीचा प्रादुर्भाव झाला आहे काय करावे?", "mr", ["cotton"]),
        ("कांद्यावर करपा रोगासाठी कोणती फवारणी करावी?", "mr", ["onion"]),
        ("बटाट्याच्या पिकाला कोणते खत द्यावे?", "mr", ["potato"]),
        ("आलू की फसल में पत्तियां पीली हो रही हैं।", "hi", ["potato"]),
        ("प्याज में रोग नियंत्रण कैसे करें?", "hi", ["onion"]),
    ]
    for query, ui_lang, expected_ids in sentences:
        hits = _run_match(query, ui_lang)
        assert [h["crop"]["crop_id"] for h in hits] == expected_ids, f"{query!r} -> {hits}"


def test_edge_cases_and_false_match_prevention():
    # Case, extra whitespace, and punctuation (including Devanagari danda)
    for q, cid in [
        ("POTATO", "potato"),
        ("  potato  ", "potato"),
        ("yellow   leaves   in   potato", "potato"),
        ("आलू।", "potato"),
        ("कांदा।", "onion"),
        ("pyaj", "onion"),
        ("alu", "potato"),
        ("gavha", "wheat"),
        ("gehun", "wheat"),
    ]:
        hits = _run_match(q, "en")
        assert [h["crop"]["crop_id"] for h in hits] == [cid], f"{q!r} -> {hits}"

    # Partial words, empty input, backspacing, unsupported language scripts, and stopword collisions
    for no_hit in [
        "",
        "   ",
        "pot",
        "potat",
        "oni",
        "tomat",
        "मकान",          # Hindi "house" must not match 3-char "मका" (Maize)
        "tell us about weather",
        "আলু",           # Bengali (not attested in data/crop_name_aliases.json)
        "வெங்காயம்",     # Tamil Onion (not attested in source data)
        "پیاز",          # Urdu Onion (0 Urdu records in corpus)
    ]:
        assert _run_match(no_hit, "en") == [], f"Unexpected hit on {no_hit!r}"

    # Backspacing and editing progression
    assert [h["crop"]["crop_id"] for h in _run_match("potato", "en")] == ["potato"]
    assert _run_match("potat", "en") == []
    assert [h["crop"]["crop_id"] for h in _run_match("yellow leaves in onion", "en")] == ["onion"]
    assert _run_match("कांद", "mr") == []

    # Stopwords must not trigger Mango ("आम") or Sugarcane ("us") alongside another crop
    assert [h["crop"]["crop_id"] for h in _run_match("आम्ही कापसावर फवारणी केली", "mr")] == ["cotton"]
    assert [h["crop"]["crop_id"] for h in _run_match("tell us about potato", "en")] == ["potato"]

    # Multiple crops and longest-phrase precedence without duplicate chips
    multi = _run_match("wheat, paddy and cotton pest control", "en")
    assert [h["crop"]["crop_id"] for h in multi] == ["wheat", "paddy", "cotton"]
    assert [h["crop"]["crop_id"] for h in _run_match("शिमला मिर्च और टमाटर", "hi")] == ["capsicum", "tomato"]
    assert [h["crop"]["crop_id"] for h in _run_match("green gram and bitter gourd", "en")] == ["green_gram", "bitter_gourd"]


def test_provenance_and_review_statuses_against_corpus():
    doc = json.loads(ALIASES_PATH.read_text(encoding="utf-8"))
    corpus_by_id = {
        r["id"]: r
        for r in (json.loads(l) for l in CORPUS_PATH.read_text(encoding="utf-8").splitlines() if l.strip())
    }
    assert len(doc["crops"]) == 47
    for crop in doc["crops"]:
        seen_display = set()
        for a in crop["aliases"]:
            assert a["canonical_crop"] == crop["canonical_name"]
            assert a["language"] and a["language_code"] and a["script"]
            assert a["human_reviewed"] is False
            assert a["verification_status"] in {"corpus_attested_draft", "repo_draft"}
            if a["display_chip"]:
                key = (a["language_code"], a["name"].lower())
                assert key not in seen_display
                seen_display.add(key)
            if a["verification_status"] == "corpus_attested_draft":
                assert a["corpus_hits"] > 0
                rec_id = a["source_record"]
                assert rec_id in corpus_by_id
                assert corpus_by_id[rec_id]["crop"] == crop["kcc_label"]
            else:
                assert a["source_record"] is None and a["corpus_hits"] == 0
        for cand in crop.get("unverified_candidates", []):
            assert cand["display_chip"] is False and cand["human_reviewed"] is False


def test_search_integration_preserves_query_and_endpoints():
    from app.main import app

    client = TestClient(app)
    res_aliases = client.get("/api/crop-aliases")
    assert res_aliases.status_code == 200 and len(res_aliases.json()["crops"]) == 47

    queries = [
        ("yellow leaves in potato", "en"),
        ("potato pest control", "en"),
        ("onion blight treatment", "en"),
        ("cotton bollworm control", "en"),
        ("कांद्यावर करपा रोग", "mr"),
        ("टमाटर की पत्तियां पीली पड़ रही हैं", "hi"),
        ("soil pH testing", "en"),
    ]
    for q, lang in queries:
        r = client.post("/api/search", json={"q": q, "lang": lang})
        assert r.status_code == 200
        body = r.json()
        assert body["query"] == q
        assert "words" in body and "meaning" in body and "facets" in body

    # Verify crop filter still works cleanly alongside preserved query
    r_filt = client.post("/api/search", json={"q": "yellow leaves in potato", "lang": "en", "crop": "Potato"})
    assert r_filt.status_code == 200
    assert r_filt.json()["query"] == "yellow leaves in potato"
    assert r_filt.json()["filter"]["crop"] == "Potato"

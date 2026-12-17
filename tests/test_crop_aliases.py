"""Tests for data/crop_name_aliases.json provenance and app/static/crop_match.js recognition."""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ALIASES_PATH = ROOT / "data" / "crop_name_aliases.json"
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


def test_aliases_schema_and_provenance():
    doc = json.loads(ALIASES_PATH.read_text(encoding="utf-8"))
    assert len(doc["crops"]) == 47
    by_id = {c["crop_id"]: c for c in doc["crops"]}
    onion = by_id["onion"]
    assert {a["language_code"] for a in onion["aliases"] if a["display_chip"]} == {"en", "mr", "hi"}
    assert any(c["name"] == "pyaaz" and c["source_record"] is None for c in onion["unverified_candidates"])
    potato = by_id["potato"]
    assert {a["language_code"] for a in potato["aliases"] if a["display_chip"]} == {"en", "mr", "hi", "gu", "pa"}
    for crop in doc["crops"]:
        for a in crop["aliases"]:
            assert a["human_reviewed"] is False
            if a["corpus_hits"] > 0:
                assert a["source_record"].startswith("kcc")


def test_all_required_crop_queries():
    cases = [
        ("potato", "potato"),
        ("Potato", "potato"),
        ("aaloo", "potato"),
        ("aloo", "potato"),
        ("बटाटा", "potato"),
        ("आलू", "potato"),
        ("pyaaz", "onion"),
        ("pyaz", "onion"),
        ("onion", "onion"),
        ("कांदा", "onion"),
        ("प्याज़", "onion"),
        ("yellow leaves in potato", "potato"),
        ("potato pest control", "potato"),
        ("कांद्यावरील करपा रोग", "onion"),
    ]
    for query, expected_id in cases:
        hits = _run_match(query, "en")
        assert [h["crop"]["crop_id"] for h in hits] == [expected_id], f"Failed on {query!r}: {hits}"
        chip_keys = [(c["language_code"], c["name"].lower()) for c in hits[0]["chips"]]
        assert len(chip_keys) == len(set(chip_keys)), f"Duplicate chips for {query!r}"


def test_no_false_partials_backspacing_and_multiple_crops():
    assert _run_match("potat", "en") == []
    assert _run_match("oni", "en") == []
    assert _run_match("tell us about weather", "en") == []
    assert _run_match("", "en") == []
    multi = _run_match("onion and potato pest", "en")
    assert [h["crop"]["crop_id"] for h in multi] == ["onion", "potato"]
    caps = _run_match("शिमला मिर्च रोग", "hi")
    assert [h["crop"]["crop_id"] for h in caps] == ["capsicum"]

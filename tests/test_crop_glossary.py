"""Verify the client-side multilingual crop glossary matches app/agri_words.py and recognises variants."""
import json
import subprocess
from pathlib import Path

from app.agri_words import CROPS, OTHER_FORMS

ROOT = Path(__file__).resolve().parent.parent
LABELS_JS = ROOT / "app" / "static" / "labels.js"


def _run_js(expr: str):
    code = f"{LABELS_JS.read_text(encoding='utf-8')}\nconsole.log(JSON.stringify({expr}));"
    res = subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


def test_glossary_covers_agri_words():
    glossary = {e["key"]: e for e in _run_js("CROP_GLOSSARY")}
    for label, (en, mr, hi, mr_rom, hi_rom) in CROPS.items():
        assert label in glossary, f"Missing crop {label!r} in CROP_GLOSSARY"
        entry = glossary[label]
        assert entry["mr"] == mr and entry["hi"] == hi
        assert entry["en"].lower() == en.lower()
        aliases = {a.lower() for a in entry["aliases"]}
        for form in (en, mr, hi, mr_rom, hi_rom, *OTHER_FORMS.get(label, [])):
            assert form.lower() in aliases, f"Missing alias {form!r} for {label!r}"


def test_recognize_examples_and_backspacing():
    cases = [
        ("potato", "en", ["Potato"]),
        ("आलू", "en", ["Potato"]),
        ("batata", "en", ["Potato"]),
        ("yellow leaves in potato", "en", ["Potato"]),
        ("onion", "en", ["Onion"]),
        ("कांदा", "mr", ["Onion"]),
        ("प्याज", "hi", ["Onion"]),
        ("प्याज़", "hi", ["Onion"]),
        ("pyaz", "en", ["Onion"]),
        ("कांद्यावर करपा रोग", "mr", ["Onion"]),
        ("tomato", "en", ["Tomato"]),
        ("cotton", "en", ["Cotton (Kapas)"]),
        ("कापूस", "mr", ["Cotton (Kapas)"]),
        ("wheat", "en", ["Wheat"]),
        ("paddy", "en", ["Paddy (Dhan)"]),
        ("brinjal", "en", ["Brinjal"]),
        ("शिमला मिर्च", "hi", ["Capsicum"]),
        ("green gram", "en", ["Green Gram (Moong Bean/ Moong)"]),
        ("potat", "en", []),
        ("tell us about weather", "en", []),
        ("", "en", []),
    ]
    for query, ui_lang, expected_keys in cases:
        got = [e["key"] for e in _run_js(f"recognizeCrops({json.dumps(query)}, {json.dumps(ui_lang)})")]
        assert got == expected_keys, f"Query {query!r} ({ui_lang}) -> {got}, expected {expected_keys}"

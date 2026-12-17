"""Build data/crop_name_aliases.json from real repository sources with provenance.

Sources inspected (no machine translation, no AI models):
- data/corpus.jsonl (45,000 cleaned KCC transcripts: English, Marathi, Hindi + sparse mixed-script snippets)
- data/prepared_generated.jsonl (rule-generated questions from app/agri_words.py)
- app/agri_words.py (CROPS, OTHER_FORMS — developer draft lists)
- app/static/labels.js (CROP_NAMES — developer draft UI chip labels)

Usage: python scripts/build_crop_aliases.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.agri_words import CROPS, OTHER_FORMS  # noqa: E402

OUT = ROOT / "data" / "crop_name_aliases.json"

# Additional crop entries present in app/static/labels.js CROP_NAMES but not in app/agri_words.CROPS.
EXTRA_LABELS_CROPS: dict[str, tuple[str, str, str]] = {
    "Citrus": ("Citrus", "लिंबूवर्गीय फळे", "नींबू वर्गीय फल"),
    "Drum Stick": ("Drum Stick", "शेवगा", "सहजन"),
    "Pumpkin": ("Pumpkin", "भोपळा", "कद्दू"),
}

# Parenthetical / common KCC crop label variants already present in CROPS / CROP_NAMES keys or corpus questions.
EXTRA_REPO_ALIASES: dict[str, list[tuple[str, str, str, str]]] = {
    "Cotton (Kapas)": [("English", "en", "Latin", "kapas")],
    "Onion": [("Hindi", "hi", "Devanagari", "प्याज़"), ("English", "en", "Latin", "Onions")],
    "Potato": [("English", "en", "Latin", "potatoes"), ("Hindi (romanised)", "hi-Latn", "Latin", "aaloo")],
    "Chillies": [("English", "en", "Latin", "chillies")],
    "Sugarcane (Noble Cane)": [("English", "en", "Latin", "noble cane")],
    "Bengal Gram (Gram/Chick Pea/Kabuli/Chana)": [
        ("English", "en", "Latin", "bengal gram"),
        ("English", "en", "Latin", "chick pea"),
        ("English", "en", "Latin", "chickpea"),
        ("English", "en", "Latin", "kabuli"),
    ],
    "Pigeon pea (red gram/arhar/tur)": [("English", "en", "Latin", "red gram")],
    "Groundnut (pea nut/mung phalli)": [
        ("English", "en", "Latin", "pea nut"),
        ("English", "en", "Latin", "peanut"),
        ("Hindi (romanised)", "hi-Latn", "Latin", "mung phalli"),
    ],
    "Orange": [("Marathi", "mr", "Devanagari", "संत्री")],  # from app/static/labels.js
    "Bhindi(Okra/Ladysfinger)": [("English", "en", "Latin", "ladysfinger")],
    "Green Gram (Moong Bean/ Moong)": [("English", "en", "Latin", "moong bean")],
    "Black Gram (urd bean)": [("English", "en", "Latin", "urd bean")],
    "Sorghum (Jowar/Great Millet)": [("English", "en", "Latin", "sorghum"), ("English", "en", "Latin", "great millet")],
    "Pearl Millet (Bajra/Bulrush Millet/Spiked Millet)": [
        ("English", "en", "Latin", "pearl millet"),
        ("English", "en", "Latin", "bulrush millet"),
        ("English", "en", "Latin", "spiked millet"),
    ],
    "Sesame (Gingelly/Til)/Sesamum": [("English", "en", "Latin", "gingelly"), ("English", "en", "Latin", "sesamum")],
    "Pea (Vegetable)": [("English", "en", "Latin", "pea")],
    "Drum Stick": [("English", "en", "Latin", "drumstick")],
}

# Exact base crop names directly attested in non-Devanagari / non-Latin snippets inside data/corpus.jsonl.
# Every entry here is checked against data/corpus.jsonl at build time.
CORPUS_REGIONAL_ATTESTED: dict[str, list[tuple[str, str, str, str]]] = {
    "Potato": [("Gujarati", "gu", "Gujarati", "બટાકા"), ("Punjabi", "pa", "Gurmukhi", "ਆਲੂ")],
    "Tomato": [("Gujarati", "gu", "Gujarati", "ટામેટા")],
    "Green Gram (Moong Bean/ Moong)": [("Gujarati", "gu", "Gujarati", "મગ")],
    "Bitter Gourd": [("Gujarati", "gu", "Gujarati", "કારેલા")],
    "Ginger": [("Gujarati", "gu", "Gujarati", "આદુ")],
    "Maize (Makka)": [("Gujarati", "gu", "Gujarati", "મકાઈ"), ("Punjabi", "pa", "Gurmukhi", "ਮੱਕੀ")],
    "Bhindi(Okra/Ladysfinger)": [("Gujarati", "gu", "Gujarati", "ભીંડા")],
    "Watermelon": [("Gujarati", "gu", "Gujarati", "તરબૂચ")],
    "Pigeon pea (red gram/arhar/tur)": [("Gujarati", "gu", "Gujarati", "તુવેર")],
    "Cotton (Kapas)": [("Gujarati", "gu", "Gujarati", "કપાસ"), ("Tamil", "ta", "Tamil", "பருத்தி")],
    "Paddy (Dhan)": [("Gujarati", "gu", "Gujarati", "ડાંગર"), ("Tamil", "ta", "Tamil", "நெல்")],
    "Lemon": [("Gujarati", "gu", "Gujarati", "લીંબુ"), ("Punjabi", "pa", "Gurmukhi", "ਨੀਂਬੂ")],
    "Wheat": [("Punjabi", "pa", "Gurmukhi", "ਕਣਕ")],
    "Bottle Gourd": [("Punjabi", "pa", "Gurmukhi", "ਕੱਦੂ")],
    "Sugarcane (Noble Cane)": [("Punjabi", "pa", "Gurmukhi", "ਕਮਾਦ"), ("Tamil", "ta", "Tamil", "கரும்பு")],
    "Mango": [("Punjabi", "pa", "Gurmukhi", "ਅੰਬ")],
    "Sesame (Gingelly/Til)/Sesamum": [("Punjabi", "pa", "Gurmukhi", "ਤਿਲ"), ("Tamil", "ta", "Tamil", "எள்")],
    "Groundnut (pea nut/mung phalli)": [("Tamil", "ta", "Tamil", "நிலக்கடலை"), ("Tamil", "ta", "Tamil", "மணிலா")],
    "Black Gram (urd bean)": [("Tamil", "ta", "Tamil", "உளுந்து")],
    "Turmeric": [("Tamil", "ta", "Tamil", "மஞ்சள்")],
    "Brinjal": [("Odia", "or", "Odia", "ବାଇଗଣ")],
}

# Candidate entries kept separate (not promoted to verified display chips).
UNVERIFIED_CANDIDATES: dict[str, list[dict]] = {
    "Onion": [
        {
            "language": "Hindi (romanised)",
            "language_code": "hi-Latn",
            "script": "Latin",
            "name": "pyaaz",
            "dataset_source": "user_requested_spelling_variant",
            "source_record": None,
            "corpus_hits": 0,
            "verification_status": "unverified_candidate",
            "note": "Common romanised spelling of प्याज़; 0 occurrences in data/corpus.jsonl or app/agri_words.py (corpus uses 'pyaj' in kcc008962 and agri_words uses 'pyaz').",
        },
        {
            "language": "Punjabi",
            "language_code": "pa",
            "script": "Gurmukhi",
            "name": "ਗੰਢਿਆਂ",
            "dataset_source": "KCC corpus (data/corpus.jsonl)",
            "source_record": "kcc033584",
            "corpus_hits": 1,
            "verification_status": "unverified_inflected_form",
            "note": "Inflected oblique plural form in kcc033584 ('ਗੰਢਿਆਂ ਦੀਆਂ ਭੂਕਾਂ'); base form 'ਗੰਢੇ' absent from corpus.",
        },
    ],
    "Paddy (Dhan)": [
        {
            "language": "Punjabi",
            "language_code": "pa",
            "script": "Gurmukhi",
            "name": "ਝੋਨੇ",
            "dataset_source": "KCC corpus (data/corpus.jsonl)",
            "source_record": "kcc000326",
            "corpus_hits": 9,
            "verification_status": "unverified_inflected_form",
            "note": "Inflected oblique form in KCC Punjabi snippets; base form 'ਝੋਨਾ' absent.",
        }
    ],
    "Cotton (Kapas)": [
        {
            "language": "Punjabi",
            "language_code": "pa",
            "script": "Gurmukhi",
            "name": "ਨਰਮੇ",
            "dataset_source": "KCC corpus (data/corpus.jsonl)",
            "source_record": "kcc023780",
            "corpus_hits": 2,
            "verification_status": "unverified_inflected_form",
            "note": "Inflected oblique form of Narma cotton in KCC Punjabi snippets.",
        }
    ],
    "Sorghum (Jowar/Great Millet)": [
        {
            "language": "Kannada",
            "language_code": "kn",
            "script": "Kannada",
            "name": "ಜೋಳದ",
            "dataset_source": "KCC corpus (data/corpus.jsonl)",
            "source_record": "kcc034904",
            "corpus_hits": 1,
            "verification_status": "unverified_inflected_form",
            "note": "Inflected genitive form ('ಜೋಳದ ಇಳುವರಿ') in kcc034904.",
        }
    ],
}


def _slug(label: str, en: str) -> str:
    base = re.sub(r"[^a-z0-9]+", "_", en.lower()).strip("_")
    return base or re.sub(r"[^a-z0-9]+", "_", label.lower()).strip("_")


def _find_hits(crop_rows: list[dict], term: str) -> tuple[int, str | None]:
    tl = term.lower()
    is_ascii = term.isascii()
    pat = re.compile(r"(?i)(?<![a-z0-9])" + re.escape(tl) + r"(?![a-z0-9])") if is_ascii else None
    hits = []
    for r in crop_rows:
        txt = r.get("question", "") + " " + r.get("answer", "")
        if is_ascii:
            if pat.search(txt):
                hits.append(r["id"])
        elif term in txt:
            hits.append(r["id"])
    return len(hits), (hits[0] if hits else None)


def _display_en(en: str) -> str:
    return " ".join(w.capitalize() for w in en.split())


def main() -> int:
    corpus = [json.loads(l) for l in (ROOT / "data" / "corpus.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    by_crop: dict[str, list[dict]] = {}
    for r in corpus:
        by_crop.setdefault(r["crop"], []).append(r)

    crops_out = []
    all_specs: list[tuple[str, str, str, str, str | None, str | None]] = [
        (lbl, _display_en(en), mr, hi, mr_rom, hi_rom)
        for lbl, (en, mr, hi, mr_rom, hi_rom) in CROPS.items()
    ] + [(lbl, en, mr, hi, None, None) for lbl, (en, mr, hi) in EXTRA_LABELS_CROPS.items()]

    for label, en_disp, mr, hi, mr_rom, hi_rom in all_specs:
        crows = by_crop.get(label, [])
        aliases = []
        seen = set()

        def add_alias(lang_name: str, code: str, script: str, name: str, repo_src: str, display_chip: bool) -> None:
            key = (code, name.lower())
            if key in seen:
                return
            seen.add(key)
            cnt, rec_id = _find_hits(crows, name)
            if cnt > 0:
                ds = repo_src if repo_src.startswith("KCC corpus") else f"KCC corpus (data/corpus.jsonl) + {repo_src}"
                status = "corpus_attested_draft"
            else:
                ds = repo_src
                status = "repo_draft"
            aliases.append({
                "canonical_crop": en_disp,
                "language": lang_name,
                "language_code": code,
                "script": script,
                "name": name,
                "dataset_source": ds,
                "source_record": rec_id,
                "corpus_hits": cnt,
                "verification_status": status,
                "human_reviewed": False,
                "display_chip": display_chip,
            })

        # Primary language entries (one canonical display chip per language)
        add_alias("English", "en", "Latin", en_disp, "app/agri_words.py", True)
        add_alias("Marathi", "mr", "Devanagari", mr, "app/agri_words.py + app/static/labels.js", True)
        add_alias("Hindi", "hi", "Devanagari", hi, "app/agri_words.py + app/static/labels.js", True)

        if mr_rom:
            add_alias("Marathi (romanised)", "mr-Latn", "Latin", mr_rom, "app/agri_words.py", False)
        if hi_rom:
            add_alias("Hindi (romanised)", "hi-Latn", "Latin", hi_rom, "app/agri_words.py", False)

        for form in OTHER_FORMS.get(label, []):
            if any("\u0900" <= ch <= "\u097f" for ch in form):
                add_alias("Marathi/Hindi stem", "dev-stem", "Devanagari", form, "app/agri_words.py:OTHER_FORMS", False)
            else:
                add_alias("Romanised/English variant", "latn-var", "Latin", form, "app/agri_words.py:OTHER_FORMS", False)

        for lang_name, code, script, name in EXTRA_REPO_ALIASES.get(label, []):
            src = "app/static/labels.js" if name == "संत्री" else "KCC crop label / data/corpus.jsonl"
            add_alias(lang_name, code, script, name, src, False)

        for lang_name, code, script, name in CORPUS_REGIONAL_ATTESTED.get(label, []):
            cnt, rec_id = _find_hits(crows, name)
            assert cnt > 0 and rec_id is not None, f"Expected corpus attestation for {label} {name!r}"
            add_alias(lang_name, code, script, name, "KCC corpus (data/corpus.jsonl)", True)

        cands = []
        for c in UNVERIFIED_CANDIDATES.get(label, []):
            cands.append({"canonical_crop": en_disp, "human_reviewed": False, "display_chip": False, **c})

        crops_out.append({
            "crop_id": _slug(label, en_disp),
            "kcc_label": label,
            "canonical_name": en_disp,
            "aliases": aliases,
            "unverified_candidates": cands,
        })

    doc = {
        "version": "1.0",
        "description": (
            "Structured multilingual crop-name glossary curated strictly from data/corpus.jsonl (KCC transcripts), "
            "app/agri_words.py, and app/static/labels.js. Entries remain draft/pending human team verification; "
            "unavailable regional languages are not invented or machine-translated."
        ),
        "languages_investigated": {
            "English": {"code": "en", "status": "attested_across_corpus", "corpus_records": 15000},
            "Marathi": {"code": "mr", "status": "attested_across_corpus_draft_labels", "corpus_records": 15000},
            "Hindi": {"code": "hi", "status": "attested_across_corpus_draft_labels", "corpus_records": 15000},
            "Gujarati": {"code": "gu", "status": "partial_mixed_script_only", "note": "32 mixed-script records in corpus.jsonl; attested for 12 specific crops (e.g. Potato બટાકા in kcc001490), 0 for Onion."},
            "Punjabi": {"code": "pa", "status": "partial_mixed_script_only", "note": "39 mixed-script records in corpus.jsonl; base nouns attested for 8 crops (e.g. Potato ਆਲੂ in kcc014759)."},
            "Tamil": {"code": "ta", "status": "partial_mixed_script_only", "note": "40 mixed-script records in corpus.jsonl; attested for 7 crops (e.g. Paddy நெல் in kcc000512), 0 for Onion or Potato."},
            "Odia": {"code": "or", "status": "partial_mixed_script_only", "note": "11 mixed-script records in corpus.jsonl; attested for Brinjal (ବାଇଗଣ, kcc033386)."},
            "Kannada": {"code": "kn", "status": "unverified_sparse_only", "note": "21 noisy mixed-script snippets (1 inflected candidate ಜೋಳದ in kcc034904); 0 for Onion or Potato."},
            "Bengali": {"code": "bn", "status": "unavailable_no_crop_names", "note": "13 noisy mixed-script snippets; 0 reliable Bengali crop names."},
            "Urdu": {"code": "ur", "status": "unavailable_zero_records", "note": "0 Arabic/Urdu-script records in corpus.jsonl."},
        },
        "crops": crops_out,
    }
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(crops_out)} crops to {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

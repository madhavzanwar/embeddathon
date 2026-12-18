"""Automated UI and API i18n verification tests (Python + Node).

Covers all 9 UI languages (mr, hi, en, ta, gu, pa, te, or, bn), regional
answer-language display codes (kn, ml), labels.js localization & English
parenthetical stripping, crop_match.js Indic/Latin tokenization, style.css
mobile chip wrapping & landing rules, index.html structure & ?v=4 tags,
and FastAPI i18n endpoints.
"""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app
from app.textutil import LANGS

ROOT = Path(__file__).resolve().parent.parent
STATIC = ROOT / "app" / "static"
INDEX_HTML = STATIC / "index.html"
STYLE_CSS = STATIC / "style.css"
APP_JS = STATIC / "app.js"
LABELS_JS = STATIC / "labels.js"
CROP_MATCH_JS = STATIC / "crop_match.js"
ALIASES_JSON = ROOT / "data" / "crop_name_aliases.json"

EXPECTED_UI_LANGS = ["mr", "hi", "en", "ta", "gu", "pa", "te", "or", "bn"]
EXPECTED_BETA_LANGS = {"or", "bn"}
EXPECTED_NATIVE_9 = {
    "mr": "मराठी",
    "hi": "हिन्दी",
    "en": "English",
    "ta": "தமிழ்",
    "gu": "ગુજરાતી",
    "pa": "ਪੰਜਾਬੀ",
    "te": "తెలుగు",
    "or": "ଓଡ଼ିଆ",
    "bn": "বাংলা",
}
EXPECTED_LANG_NATIVE = {
    **EXPECTED_NATIVE_9,
    "kn": "ಕನ್ನಡ",
    "ml": "മലയാളം",
}
REQUIRED_UI_KEYS = {
    "title", "sub", "label", "go", "ex", "note", "home", "back", "m", "w",
    "asked", "date", "nsTitle", "nsText", "call", "diff", "nores", "loading",
    "lang", "same", "dose", "weakTitle", "weakText", "pickCrop", "pickState",
    "all", "ansLang", "sugg", "more", "less", "mon", "cropDraft", "cropCand",
    "cropTap", "cropSrc", "cropSt", "cropPending", "codes",
}
REQUIRED_NOTICE_CODES = {
    "Prepared", "ApiEnded", "ApiUnavailable", "RateLimited",
    "NotConfigured", "BudgetExhausted", "Saved", "Similar",
}
INDIC_8 = ["mr", "hi", "gu", "pa", "ta", "te", "or", "bn"]

# Lightweight DOM + browser globals shim so app/static/app.js executes cleanly in Node.
_NODE_DOM_SHIM = r"""
const fs = require("fs");

class FakeClassList {
  constructor(el) { this.el = el; this._set = new Set(); }
  _syncFrom(cls) {
    this._set = new Set(String(cls || "").trim().split(/\s+/).filter(Boolean));
  }
  add(...names) { names.forEach(n => this._set.add(n)); this.el._className = [...this._set].join(" "); }
  remove(...names) { names.forEach(n => this._set.delete(n)); this.el._className = [...this._set].join(" "); }
  toggle(name, force) {
    const on = force === undefined ? !this._set.has(name) : Boolean(force);
    if (on) this._set.add(name); else this._set.delete(name);
    this.el._className = [...this._set].join(" ");
    return on;
  }
  contains(name) { return this._set.has(name); }
}

class FakeElement {
  constructor(tagName, id = "") {
    this.tagName = String(tagName || "DIV").toUpperCase();
    this.id = id;
    this.children = [];
    this.attributes = {};
    this.dataset = {};
    this._className = "";
    this.classList = new FakeClassList(this);
    this.hidden = false;
    this.disabled = false;
    this.value = "";
    this.lang = "";
    this.title = "";
    this.tabIndex = 0;
    this.scrollLeft = 0;
    this.scrollHeight = 0;
    this.clientHeight = 100;
    this.clientWidth = 360;
    this.offsetLeft = 0;
    this.offsetWidth = 60;
    this._text = "";
    this._innerHTML = "";
    this.onclick = null;
    this.onkeydown = null;
  }
  get className() { return this._className; }
  set className(v) { this._className = String(v || ""); this.classList._syncFrom(this._className); }
  get firstElementChild() { return this.children.find(c => c instanceof FakeElement) || null; }
  get textContent() {
    if (this.children.length) {
      return this.children.map(c => typeof c === "string" ? c : c.textContent).join("");
    }
    return this._text;
  }
  set textContent(v) {
    this.children = [];
    this._text = v == null ? "" : String(v);
  }
  get innerHTML() { return this._innerHTML; }
  set innerHTML(v) {
    this.children = [];
    this._text = "";
    this._innerHTML = String(v || "");
  }
  append(...nodes) {
    for (const n of nodes) {
      if (n == null) continue;
      this.children.push(typeof n === "object" ? n : String(n));
    }
  }
  replaceChildren(...nodes) {
    this.children = [];
    this._text = "";
    this.append(...nodes);
  }
  setAttribute(k, v) { this.attributes[k] = String(v); }
  getAttribute(k) { return Object.prototype.hasOwnProperty.call(this.attributes, k) ? this.attributes[k] : null; }
  hasAttribute(k) { return Object.prototype.hasOwnProperty.call(this.attributes, k); }
  addEventListener() {}
  focus() {}
  querySelectorAll(sel) {
    const out = [];
    const matchOne = el => {
      if (sel.startsWith(".")) return el.classList.contains(sel.slice(1));
      const m = sel.match(/^\[data-([a-zA-Z0-9_-]+)="([^"]*)"\]$/);
      if (m) return el.dataset[m[1]] === m[2];
      return false;
    };
    const walk = node => {
      for (const ch of node.children) {
        if (ch instanceof FakeElement) {
          if (matchOne(ch)) out.push(ch);
          walk(ch);
        }
      }
    };
    if (sel === "#cards .card") {
      const cards = document.getElementById("cards");
      return cards.children.filter(c => c instanceof FakeElement && c.classList.contains("card"));
    }
    walk(this);
    return out;
  }
  querySelector(sel) {
    if (sel === ".ns-icon") {
      let icon = this.children.find(c => c instanceof FakeElement && c.classList.contains("ns-icon"));
      if (!icon) { icon = new FakeElement("div"); icon.className = "ns-icon"; this.append(icon); }
      return icon;
    }
    return this.querySelectorAll(sel)[0] || null;
  }
}

const _byId = new Map();
const document = {
  documentElement: new FakeElement("HTML"),
  body: new FakeElement("BODY"),
  getElementById(id) {
    if (!_byId.has(id)) _byId.set(id, new FakeElement("DIV", id));
    return _byId.get(id);
  },
  createElement(tag) { return new FakeElement(tag); },
  querySelectorAll(sel) { return document.body.querySelectorAll(sel); },
};
const _store = new Map();
const localStorage = {
  getItem: k => (_store.has(k) ? _store.get(k) : null),
  setItem: (k, v) => _store.set(k, String(v)),
};
const location = { hash: "", pathname: "/", search: "" };
const history = { state: null, pushState(s, _t, u) { this.state = s; }, replaceState(s) { this.state = s; }, back() {} };
const window = { addEventListener() {}, scrollTo() {} };
const requestAnimationFrame = fn => fn();
const fetch = () => Promise.resolve({ json: () => Promise.resolve({}) });
"""


def _run_node(script: str) -> dict:
    res = subprocess.run(
        ["node", "-"],
        input=script,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    return json.loads(res.stdout)


def _load_app_script(body_js: str) -> dict:
    script = "\n".join([
        _NODE_DOM_SHIM,
        fs_read(LABELS_JS),
        fs_read(CROP_MATCH_JS),
        fs_read(APP_JS),
        body_js,
    ])
    return _run_node(script)


def fs_read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


# ------------------------------------------------------------------ 1, 2, 3: app.js i18n
def test_t_languages_required_keys_and_functions():
    payload = _load_app_script("""
const out = {
  tLangs: Object.keys(T),
  entries: {},
  examples: {},
};
for (const l of Object.keys(T)) {
  const e = T[l];
  const codes = {};
  for (const [ck, fn] of Object.entries(e.codes || {})) {
    codes[ck] = typeof fn === "function" ? fn("2026-12-17", "cotton pest") : null;
  }
  out.entries[l] = {
    keys: Object.keys(e),
    strings: Object.fromEntries(
      Object.entries(e).filter(([, v]) => typeof v === "string")
    ),
    diff0: typeof e.diff === "function" ? e.diff(0) : null,
    diff4: typeof e.diff === "function" ? e.diff(4) : null,
    same3: typeof e.same === "function" ? e.same(3, " (2021)") : null,
    mon: e.mon,
    lang: e.lang,
    codes,
  };
  out.examples[l] = EXAMPLES[l] || EXTRA_EXAMPLES[l] || null;
}
console.log(JSON.stringify(out));
""")

    assert set(payload["tLangs"]) == set(EXPECTED_UI_LANGS)
    assert len(payload["tLangs"]) == 9

    for lang_code in EXPECTED_UI_LANGS:
        entry = payload["entries"][lang_code]
        assert REQUIRED_UI_KEYS <= set(entry["keys"]), f"Missing UI keys in T.{lang_code}"

        # All plain string keys must be non-empty strings
        for k, v in entry["strings"].items():
            assert isinstance(v, str) and v.strip(), f"Empty T.{lang_code}.{k}"

        assert "1800-180-1551" in entry["strings"]["note"], f"Helpline missing in T.{lang_code}.note"
        assert "1800-180-1551" in entry["strings"]["call"], f"Helpline missing in T.{lang_code}.call"

        # Callable formatters
        assert entry["diff0"] == ""
        assert isinstance(entry["diff4"], str) and "4" in entry["diff4"] and "{n}" not in entry["diff4"]
        assert isinstance(entry["same3"], str) and "3" in entry["same3"] and "(2021)" in entry["same3"]
        assert "{n}" not in entry["same3"] and "{y}" not in entry["same3"]

        # Notice code formatters
        if lang_code == "en":
            assert entry["codes"] == {}
        else:
            assert set(entry["codes"]) == REQUIRED_NOTICE_CODES
            for code_name, msg in entry["codes"].items():
                assert isinstance(msg, str) and msg.strip(), f"Empty T.{lang_code}.codes.{code_name}"
                assert "{d}" not in msg and "{q}" not in msg, f"Unreplaced placeholder in T.{lang_code}.codes.{code_name}"
            assert "2026-12-17" in entry["codes"]["Prepared"]
            assert "2026-12-17" in entry["codes"]["Saved"]
            assert "2026-12-17" in entry["codes"]["Similar"] and "cotton pest" in entry["codes"]["Similar"]

        # Example prompts exist for every UI language
        ex = payload["examples"][lang_code]
        assert isinstance(ex, list) and len(ex) >= 2
        assert all(isinstance(q, str) and q.strip() for q in ex)


def test_months_lang_labels_beta_and_rendered_chips():
    payload = _load_app_script("""
const langsByLang = {};
const monByLang = {};
for (const l of Object.keys(T)) {
  langsByLang[l] = T[l].lang;
  monByLang[l] = T[l].mon;
}
const painted = {};
for (const l of UI_LANGS) {
  lang = l;
  paint();
  const chips = document.getElementById("langs").children.map(btn => ({
    code: btn.dataset.l,
    pressed: btn.getAttribute("aria-pressed"),
    hasOnClass: btn.classList.contains("on"),
    nameText: btn.children[0] ? btn.children[0].textContent : "",
    betaElText: btn.children.find(c => c instanceof FakeElement && c.classList.contains("lang-beta"))?.textContent || null,
    fullText: btn.textContent,
  }));
  painted[l] = {
    docLang: document.documentElement.lang,
    title: document.getElementById("t-title").textContent,
    go: document.getElementById("go").textContent,
    home: document.getElementById("to-landing").textContent,
    examplesCount: document.getElementById("examples").children.length,
    chips,
  };
}
console.log(JSON.stringify({
  UI_LANGS,
  BETA_LANGS: [...BETA_LANGS],
  LANG_LABELS,
  langsByLang,
  monByLang,
  painted,
}));
""")

    assert payload["UI_LANGS"] == EXPECTED_UI_LANGS
    assert set(payload["BETA_LANGS"]) == EXPECTED_BETA_LANGS
    assert len(payload["BETA_LANGS"]) == 2
    assert payload["LANG_LABELS"] == EXPECTED_NATIVE_9

    for l in EXPECTED_UI_LANGS:
        # 12 distinct non-empty month names
        mons = payload["monByLang"][l]
        assert isinstance(mons, list) and len(mons) == 12
        assert all(isinstance(m, str) and m.strip() for m in mons)
        assert len(set(mons)) == 12

        # Clean native language map without "(Beta)" pollution
        lmap = payload["langsByLang"][l]
        assert lmap == EXPECTED_NATIVE_9
        for k, label in lmap.items():
            assert "beta" not in label.lower() and "(" not in label and ")" not in label, f"{l}.lang.{k}={label!r}"

        # Painted DOM verification per language
        p = payload["painted"][l]
        assert p["docLang"] == l
        assert p["title"] and p["go"] and p["home"]
        assert p["examplesCount"] >= 2
        assert [c["code"] for c in p["chips"]] == EXPECTED_UI_LANGS
        for c in p["chips"]:
            assert c["nameText"] == EXPECTED_NATIVE_9[c["code"]]
            assert c["pressed"] == ("true" if c["code"] == l else "false")
            assert c["hasOnClass"] is (c["code"] == l)
            if c["code"] in EXPECTED_BETA_LANGS:
                assert c["betaElText"] == "(Beta)"
            else:
                assert c["betaElText"] is None


def test_lang_native_coverage_and_card_regional_display():
    payload = _load_app_script("""
const badges = {};
lang = "en";
for (const code of ["en", "mr", "hi", "ta", "gu", "pa", "te", "or", "bn", "kn", "ml"]) {
  const el = card({
    date: "2020-05-14",
    answer: "Sample answer text",
    answer_display: "Sample answer text",
    answer_lang: code,
    same_lang: code === "en",
    question: "Sample question",
    crop: "Paddy (Dhan)",
    district: "Mandya",
    state: "Karnataka",
    has_dose: false,
    group_size: 1,
    group_years: [],
    members: [],
  }, T[lang]);
  const badge = el.querySelectorAll(".badge")[0];
  badges[code] = badge ? badge.textContent : null;
}
lang = "te";
const teCard = card({
  date: "2020-05-14",
  answer: "Sample answer",
  answer_lang: "kn",
  same_lang: false,
  question: "Q",
  crop: "Paddy (Dhan)",
  district: "Mandya",
  state: "Karnataka",
  has_dose: false,
  group_size: 1,
  group_years: [],
  members: [],
}, T[lang]);
console.log(JSON.stringify({
  LANG_NATIVE,
  badges,
  teWhen: teCard.querySelectorAll(".when")[0].children.map(c => c.textContent),
  teMeta: teCard.querySelectorAll(".meta")[0].textContent,
}));
""")

    assert payload["LANG_NATIVE"] == EXPECTED_LANG_NATIVE
    for code, native in EXPECTED_LANG_NATIVE.items():
        assert isinstance(native, str) and native.strip()
        assert "beta" not in native.lower()
        assert native in payload["badges"][code]

    # Month index 4 (May) in Telugu + Kannada native badge + Telugu crop & state labels
    assert payload["teWhen"][1] == "2020"
    assert "14 మే" == payload["teWhen"][2]
    assert "ಕನ್ನಡ" in payload["teMeta"]
    assert "వరి" in payload["teMeta"]
    assert "కర్ణాటక" in payload["teMeta"]


# ------------------------------------------------------------------ 4: labels.js
def test_labels_js_localization_and_english_parentheticals():
    payload = _run_node(f"""
{fs_read(LABELS_JS)}
const crops = Object.keys(CROP_NAMES);
const states = Object.keys(STATE_NAMES);
const cropOut = {{}};
for (const c of crops) {{
  cropOut[c] = Object.fromEntries(
    ["en", "mr", "hi", "gu", "pa", "ta", "te", "or", "bn"].map(l => [l, labelFor("crop", c, l)])
  );
}}
const stateOut = {{}};
for (const s of states) {{
  stateOut[s] = Object.fromEntries(
    ["en", "mr", "hi", "gu", "pa", "ta", "te", "or", "bn"].map(l => [l, labelFor("state", s, l)])
  );
}}
const extraEn = {{
  paddy: labelFor("crop", "Paddy (Dhan)", "en"),
  cotton: labelFor("crop", "Cotton (Kapas)", "en"),
  bengal_gram: labelFor("crop", "Bengal Gram (Gram/Chick Pea/Kabuli/Chana)", "en"),
  bhindi: labelFor("crop", "Bhindi(Okra/Ladysfinger)", "en"),
  bovine: labelFor("crop", "Bovine(Cow,Buffalo)", "en"),
  sesame: labelFor("crop", "Sesame (Gingelly/Til)/Sesamum", "en"),
  unknown_crop: labelFor("crop", "Foxtail Millet (Kangni)", "mr"),
  unknown_state: labelFor("state", "Puducherry (Pondicherry)", "hi"),
  unknown_lang: labelFor("crop", "Paddy (Dhan)", "kn"),
}};
console.log(JSON.stringify({{ CROP_NAMES, STATE_NAMES, cropOut, stateOut, extraEn }}));
""")

    assert len(payload["CROP_NAMES"]) >= 40
    assert len(payload["STATE_NAMES"]) >= 20

    for crop_key, arr in payload["CROP_NAMES"].items():
        assert len(arr) == 8, f"Expected 8 translations for crop {crop_key!r}"
        assert all(isinstance(v, str) and v.strip() for v in arr)
        for idx, lang_code in enumerate(INDIC_8):
            assert payload["cropOut"][crop_key][lang_code] == arr[idx]
        en_lbl = payload["cropOut"][crop_key]["en"]
        assert "(" not in en_lbl and ")" not in en_lbl and en_lbl.strip()

    for state_key, arr in payload["STATE_NAMES"].items():
        assert len(arr) == 8, f"Expected 8 translations for state {state_key!r}"
        assert all(isinstance(v, str) and v.strip() for v in arr)
        for idx, lang_code in enumerate(INDIC_8):
            assert payload["stateOut"][state_key][lang_code] == arr[idx]
        assert payload["stateOut"][state_key]["en"] == state_key

    assert payload["extraEn"] == {
        "paddy": "Paddy",
        "cotton": "Cotton",
        "bengal_gram": "Bengal Gram",
        "bhindi": "Bhindi",
        "bovine": "Bovine",
        "sesame": "Sesame",
        "unknown_crop": "Foxtail Millet",
        "unknown_state": "Puducherry",
        "unknown_lang": "Paddy",
    }


# ------------------------------------------------------------------ 5: crop_match.js
def test_crop_match_tokenization_all_indic_and_latin():
    samples = {
        "te": ("వరి పంటలో", ["వరి", "పంటలో"]),
        "ml": ("നെല്ല്", ["നെല്ല്"]),
        "ml_phrase": ("നെല്ല് കൃഷിയിൽ കീടം", ["നെല്ല്", "കൃഷിയിൽ", "കീടം"]),
        "ta": ("நெல் பயிரில் பூச்சி", ["நெல்", "பயிரில்", "பூச்சி"]),
        "gu": ("કપાસમાં જીવાત", ["કપાસમાં", "જીવાત"]),
        "pa": ("ਕਣਕ ਵਿੱਚ ਸੁੰਡੀ", ["ਕਣਕ", "ਵਿੱਚ", "ਸੁੰਡੀ"]),
        "or": ("ଧାନ ଫସଲରେ ପୋକ", ["ଧାନ", "ଫସଲରେ", "ପୋକ"]),
        "bn": ("ধানের মাজরা পোকা", ["ধানের", "মাজরা", "পোকা"]),
        "kn": ("ಜೋಳದ ಬೆಳೆ ರೋಗ", ["ಜೋಳದ", "ಬೆಳೆ", "ರೋಗ"]),
        "mr": ("कापसावरील बोंडअळी।", ["कापसावरील", "बोंडअळी"]),
        "hi": ("आलू में झुलसा॥", ["आलू", "में", "झुलसा"]),
        "en": ("Cotton, paddy & Wheat!", ["cotton", "paddy", "wheat"]),
    }

    payload = _run_node(f"""
const fs = require("fs");
{fs_read(CROP_MATCH_JS)}
const inputs = {json.dumps({k: v[0] for k, v in samples.items()}, ensure_ascii=False)};
const tokens = {{}};
for (const [k, text] of Object.entries(inputs)) {{
  tokens[k] = _CM_NORM(text).match(_CM_TOKEN) || [];
}}

// End-to-end matchCrops across Telugu/Malayalam/Kannada/Bengali/Odia/Tamil/Gujarati/Punjabi/Devanagari/Latin
const syntheticDoc = {{
  crops: [
    {{
      crop_id: "paddy",
      canonical_name: "Paddy",
      aliases: [
        {{ language: "Telugu", language_code: "te", script: "Telugu", name: "వరి", display_chip: true }},
        {{ language: "Malayalam", language_code: "ml", script: "Malayalam", name: "നെല്ല്", display_chip: true }},
        {{ language: "Tamil", language_code: "ta", script: "Tamil", name: "நெல்", display_chip: true }},
        {{ language: "Kannada", language_code: "kn", script: "Kannada", name: "ಭತ್ತ", display_chip: true }},
        {{ language: "Odia", language_code: "or", script: "Odia", name: "ଧାନ", display_chip: true }},
        {{ language: "Bengali", language_code: "bn", script: "Bengali", name: "ধান", display_chip: true }},
        {{ language: "Gujarati", language_code: "gu", script: "Gujarati", name: "ડાંગર", display_chip: true }},
        {{ language: "Punjabi", language_code: "pa", script: "Gurmukhi", name: "ਝੋਨਾ", display_chip: true }},
        {{ language: "Marathi", language_code: "mr", script: "Devanagari", name: "भात", display_chip: true }},
        {{ language: "English", language_code: "en", script: "Latin", name: "Paddy", display_chip: true }},
      ],
    }},
  ],
}};
const synPats = buildAliasPatterns(syntheticDoc);
const synHits = {{
  te: matchCrops("వరి పంటలో పురుగు", synPats, "te").map(h => h.crop.crop_id),
  ml: matchCrops("നെല്ല് കൃഷി", synPats, "ml").map(h => h.crop.crop_id),
  ta: matchCrops("நெல் பயிரில்", synPats, "ta").map(h => h.crop.crop_id),
  kn: matchCrops("ಭತ್ತ ಬೆಳೆ", synPats, "kn").map(h => h.crop.crop_id),
  or: matchCrops("ଧାନ ଫସଲ", synPats, "or").map(h => h.crop.crop_id),
  bn: matchCrops("ধান চাষ", synPats, "bn").map(h => h.crop.crop_id),
  gu: matchCrops("ડાંગર રોગ", synPats, "gu").map(h => h.crop.crop_id),
  pa: matchCrops("ਝੋਨਾ ਖੇਤੀ", synPats, "pa").map(h => h.crop.crop_id),
  mr: matchCrops("भात पीक", synPats, "mr").map(h => h.crop.crop_id),
  en: matchCrops("paddy crop", synPats, "en").map(h => h.crop.crop_id),
}};

// Real attested glossary check
const realDoc = JSON.parse(fs.readFileSync({json.dumps(str(ALIASES_JSON))}, "utf8"));
const realPats = buildAliasPatterns(realDoc);
const realHits = {{
  gu: matchCrops("બટાકા", realPats, "gu").map(h => h.crop.crop_id),
  pa: matchCrops("ਆਲੂ", realPats, "pa").map(h => h.crop.crop_id),
  ta: matchCrops("நெல்", realPats, "ta").map(h => h.crop.crop_id),
  or: matchCrops("ବାଇଗଣ", realPats, "or").map(h => h.crop.crop_id),
  mr: matchCrops("कापूस", realPats, "mr").map(h => h.crop.crop_id),
  hi: matchCrops("गेहूं", realPats, "hi").map(h => h.crop.crop_id),
}};
console.log(JSON.stringify({{ tokens, synHits, realHits }}));
""")

    for key, (_, expected_tokens) in samples.items():
        assert payload["tokens"][key] == expected_tokens, f"Tokenization mismatch for {key}"

    for lang_code, matched_ids in payload["synHits"].items():
        assert matched_ids == ["paddy"], f"Synthetic match failed for {lang_code}"

    assert payload["realHits"] == {
        "gu": ["potato"],
        "pa": ["potato"],
        "ta": ["paddy"],
        "or": ["brinjal"],
        "mr": ["cotton"],
        "hi": ["wheat"],
    }


# ------------------------------------------------------------------ 6 & 7: style.css & index.html
def test_style_css_landing_and_mobile_langs_wrap():
    css = STYLE_CSS.read_text(encoding="utf-8")

    # #langs flex-wrap:wrap + max-width:100% + responsive chip basis so chips wrap without mobile overflow
    langs_block = re.search(r"#langs\{([^}]*)\}", css)
    assert langs_block is not None, "#langs rule missing in style.css"
    langs_rules = langs_block.group(1)
    assert "display:flex" in langs_rules
    assert "flex-wrap:wrap" in langs_rules
    assert "max-width:100%" in langs_rules

    chip_block = re.search(r"#langs\s+\.chip\{([^}]*)\}", css)
    assert chip_block is not None, "#langs .chip rule missing in style.css"
    assert "flex:1 1 calc(33.333%" in chip_block.group(1)
    assert "min-width:88px" in chip_block.group(1)
    assert "@media (min-width:520px){#langs .chip{flex:1 1 calc(20% - 6px);min-width:96px}}" in css

    # .landing rules preserved
    landing_block = re.search(r"\.landing\{([^}]*)\}", css)
    assert landing_block is not None, ".landing rule missing in style.css"
    landing_rules = landing_block.group(1)
    assert "height:100vh" in landing_rules and "height:100svh" in landing_rules
    assert "display:grid" in landing_rules
    assert "grid-template-rows:auto auto minmax(0,1fr)" in landing_rules
    assert "overflow:hidden" in landing_rules

    for cls in [
        "body.landing-active main",
        ".landing-nav",
        ".landing-brand",
        ".landing-hero",
        ".landing-title",
        ".landing-sub",
        ".landing-cta",
        ".landing-art",
        ".landing-picture",
    ]:
        assert cls in css, f"Missing {cls} rule in style.css"


def test_index_html_structure_and_cache_bust_tags():
    html = INDEX_HTML.read_text(encoding="utf-8")

    assert '<body class="landing-active">' in html
    for elem_id in [
        "landing",
        "landing-title",
        "landing-go",
        "ask",
        "to-landing",
        "langs",
        "q",
        "crop-match",
        "go",
        "examples",
        "results",
        "back1",
        "notice",
        "tab-m",
        "tab-w",
        "weak",
        "facets1",
        "cards",
        "notsure",
        "back2",
        "ns-title",
        "ns-text",
        "call",
        "facets2",
    ]:
        assert f'id="{elem_id}"' in html, f"Missing #{elem_id} in index.html"

    # Cache-busted ?v=4 CSS and JS tags in proper load order
    css_tag = '<link rel="stylesheet" href="/static/style.css?v=4">'
    labels_tag = '<script src="/static/labels.js?v=4"></script>'
    match_tag = '<script src="/static/crop_match.js?v=4"></script>'
    app_tag = '<script src="/static/app.js?v=4"></script>'
    for tag in [css_tag, labels_tag, match_tag, app_tag]:
        assert tag in html, f"Missing cache-busted tag {tag}"

    assert html.index(labels_tag) < html.index(match_tag) < html.index(app_tag)


# ------------------------------------------------------------------ API i18n verification (app/main.py & app/textutil.py)
def test_api_textutil_langs_and_static_routes():
    assert list(LANGS.keys()) == EXPECTED_UI_LANGS
    assert LANGS == EXPECTED_NATIVE_9
    for code, label in LANGS.items():
        assert "beta" not in label.lower()

    client = TestClient(app)

    r_home = client.get("/")
    assert r_home.status_code == 200
    assert r_home.content == INDEX_HTML.read_bytes()

    for name, path in [
        ("style.css", STYLE_CSS),
        ("labels.js", LABELS_JS),
        ("crop_match.js", CROP_MATCH_JS),
        ("app.js", APP_JS),
    ]:
        res = client.get(f"/static/{name}")
        assert res.status_code == 200, f"/static/{name} failed"
        assert res.content == path.read_bytes()

    status = client.get("/api/status")
    assert status.status_code == 200
    assert status.json()["helpline"] == "1800-180-1551"

    aliases = client.get("/api/crop-aliases")
    assert aliases.status_code == 200
    assert len(aliases.json()["crops"]) >= 45


def test_api_search_multilingual_contract_across_all_9_ui_langs():
    client = TestClient(app)

    queries_by_lang = {
        "mr": "कापसावरील गुलाबी बोंडअळी नियंत्रण कसे करावे",
        "hi": "धान की फसल में पत्तियां पीली पड़ रही हैं क्या डालें",
        "en": "How to control pink bollworm in cotton",
        "ta": "நெல் பயிரில் பூச்சி தாக்குதலை எவ்வாறு கட்டுப்படுத்துவது",
        "gu": "કપાસમાં ચૂસિયા જીવાતનું નિયંત્રણ કેવી રીતે કરવું",
        "pa": "ਕਣਕ ਵਿੱਚ ਸੁੰਡੀ ਦੀ ਰੋਕਥਾਮ ਕਿਵੇਂ ਕਰੀਏ",
        "te": "వరి ఆకులు పసుపు రంగులోకి మారుతున్నాయి, ఏం చేయాలి",
        "or": "ଧାନ ଫସଲରେ ପତ୍ର ମୋଡ଼ା ଓ ରସ ଶୋଷକ ପୋକ ନିୟନ୍ତ୍ରଣ କିପରି କରିବେ",
        "bn": "ধানের মাজরা পোকা ও শোষক পোকা দমনের উপায় কী",
    }

    for lang_code, q in queries_by_lang.items():
        r = client.post("/api/search", json={"q": q, "lang": lang_code})
        assert r.status_code == 200
        body = r.json()
        assert body["lang"] == lang_code
        assert body["query"] == q
        assert body["helpline"] == "1800-180-1551"
        assert {"words", "meaning", "facets", "not_sure", "degraded"} <= set(body)
        if body.get("notice_code") and lang_code != "en":
            assert body["notice_code"] in REQUIRED_NOTICE_CODES

        # Empty query preserves selected UI language and returns not_sure=True
        r_empty = client.post("/api/search", json={"q": "   ", "lang": lang_code})
        assert r_empty.status_code == 200
        empty_body = r_empty.json()
        assert empty_body["lang"] == lang_code
        assert empty_body["not_sure"] is True

    # Regional-only or invalid lang codes safely normalize to "en" on /api/search
    for bad_lang in ["kn", "ml", "xx", ""]:
        r_bad = client.post("/api/search", json={"q": "cotton pest", "lang": bad_lang})
        assert r_bad.status_code == 200
        assert r_bad.json()["lang"] == "en"

"""Clean the KCC records into data/corpus.jsonl (+ data/heldout.jsonl for evaluation).

Rule-based only (no model). Input: parquet with the KCC schema
(StateName, DistrictName, BlockName, Season, Sector, Category, Crop, QueryType,
QueryText, KccAns, CreatedOn, year, month).

Usage: python scripts/clean_data.py data/raw/kcc_full data/raw/kcc_mirror.parquet --out data --per-lang 15000 --heldout 150
"""
from __future__ import annotations

import hashlib
import html
import json
import random
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.textutil import standard_vowels  # noqa: E402

HELPLINE = re.compile(r"1800[\s-]?180[\s-]?1551")
PHONE = re.compile(r"(?<![0-9])(?:\+?91[\s-]?)?[6-9][0-9]{4}[\s-]?[0-9]{5}(?![0-9])")
LONGNUM = re.compile(r"(?<![0-9])[0-9][0-9\s-]{8,}[0-9](?![0-9])|(?<![0-9])[0-9]{8,}(?![0-9])")
REGNO = re.compile(r"(?<![A-Za-z])[A-Z]{2}[0-9]{8,}(?![0-9])")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
URL = re.compile(r"https?://\S+|www\.\S+")
TEMPLATE = re.compile(r"^\s*farmer\s+asked\s+(?:query\s+)?(?:on|about)\s+\w+\s*\??\s*$", re.I)
GENERIC_Q = {"agri info", "agri information", "information", "query", "test", "hello", "hi", "info", "other"}
WEATHER = re.compile(r"weather|forecast|rainfall|हवामान|मौसम|वर्षा|तापमान|पाऊस", re.I)

# target mix of the final corpus (per answer language)
QUOTA = {"mr": 2500, "hi": 2500, "en": 3000}
HELDOUT_PER_LANG = 100
MAX_CROP_SHARE = 0.12   # no single crop above 12% of a language bucket
MIN_YEAR = 2015   # older advice more often names chemicals since restricted; owner can lower this


def clean_text(s: str) -> str:
    s = html.unescape(html.unescape(str(s or "")))
    s = unicodedata.normalize("NFC", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def mask_pii(s: str) -> tuple[str, int]:
    """Mask phone numbers, long digit runs, emails, URLs. Keep the KCC helpline."""
    keep = {}

    def hold(m):
        k = f"\x00{len(keep)}\x00"
        keep[k] = m.group(0)
        return k

    s = HELPLINE.sub(hold, s)
    n = 0
    for rx, tag in ((REGNO, "[id]"), (EMAIL, "[email]"), (URL, "[link]"), (PHONE, "[number]"), (LONGNUM, "[number]")):
        s, c = rx.subn(tag, s)
        n += c
    for k, v in keep.items():
        s = s.replace(k, v)
    return s, n


_INDIC_SCRIPTS = ("dev", "bn", "pa", "gu", "or", "ta", "te", "kn", "ml")
_CODE_MIXED_SHARE = 0.35


def _script_counts(s: str) -> Counter:
    c: Counter = Counter()
    for ch in s:
        o = ord(ch)
        if 0x900 <= o <= 0xD7F:
            # Count Indic base letters + combining vowel signs/marks (Mc/Mn); excludes dandas (\u0964\u0965, Po) and digits (Nd/No).
            if (ch.isalpha() or unicodedata.category(ch) in ("Mc", "Mn")) and ch not in "\u0964\u0965":
                c[_INDIC_SCRIPTS[(o - 0x900) >> 7]] += 1
        elif ch.isalpha():
            if o < 0x250:
                c["lat"] += 1
            else:
                c["oth"] += 1
    return c


def script_of(s: str) -> str:
    c = _script_counts(s)
    total = sum(c.values())
    if not total:
        return "none"
    top_script, top_n = c.most_common(1)[0]
    if len(c) > 1 and (total - top_n) / total >= _CODE_MIXED_SHARE:
        return "ambiguous_code_mixed"
    return top_script


# Word lists (rule-based, no model) to separate Marathi/Hindi, Bengali/Assamese, and romanised Hindi from English.
MR_WORDS = set("आहे आहेत करा करावी करावे करावा नियंत्रणासाठी पाण्यात पाण्यातून लिटर ग्रॅम फवारणी फवारावे आणि किंवा साठी मध्ये येत्या तुमच्या शेतकरी पिकावर पिकात घ्या द्यावे".split())
HI_WORDS = set("है हैं करें करे में का की के से को लिए और या पर किसान फसल छिड़काव डालें दें करना होता चाहिए प्रति".split())
ROMAN_HI = set("kare karen karein ke ki ka ko me mein se hai hain kisan ji dawa dava pani paani chidkav chhidkav hisab liye lie fasal khad mitti bhai aur ya par nahi hota kar karna dalen dale ghol mishran matra".split())
BN_WORDS = set("এবং জন্য থেকে করে করুন করতে হয় হবে হয়েছে পারেন কিভাবে কী দিয়ে নিয়ে মধ্যে ওপর".split())
AS_WORDS = set("আৰু বাবে পৰা কেনেকৈ হৈছে কৰক কৰিব কৰি কৰা দিব দিয়ক লগতে নহয় হয়নে কিয় পাৰি পাৰে".split())

MR_STATES = {"MAHARASHTRA", "GOA"}
HI_STATES = {
    "UTTAR PRADESH", "MADHYA PRADESH", "BIHAR", "RAJASTHAN", "HARYANA",
    "HIMACHAL PRADESH", "UTTARAKHAND", "UTTARANCHAL", "JHARKHAND", "JHARKAND",
    "CHHATTISGARH", "CHATTISGARH", "DELHI", "NCT OF DELHI", "CHANDIGARH",
}
BN_STATES = {"WEST BENGAL", "TRIPURA"}
AS_STATES = {"ASSAM"}
SINGLE_SCRIPT_LANGS = frozenset({"gu", "pa", "ta", "te", "or", "kn"})
KEEP_Q_SCRIPTS = frozenset({"lat", "dev", "bn", "pa", "gu", "or", "ta", "te", "kn"})


def _count(words: list[str], vocab: set[str]) -> int:
    return sum(1 for w in words if w in vocab)


def detect_answer_lang(answer: str, state: str = "") -> tuple[str | None, str]:
    """Heuristic label from script + word lists + state. Not a model.
    Returns (lang_or_None, detail_label), where detail_label distinguishes
    'ambiguous' (Dev), 'ambiguous_bn_as' (Bengali/Assamese), 'ambiguous_code_mixed' (>=35% secondary script),
    'romanised_hi', 'other_script', or 'none'.
    """
    sc = script_of(answer)
    if sc == "none":
        return None, "none"
    if sc == "ambiguous_code_mixed":
        return None, "ambiguous_code_mixed"
    words = _KEY_TOKEN.findall(answer.lower())
    st = state.strip().upper()
    if sc == "lat":
        roman = _count(words, ROMAN_HI)
        if roman >= 2 and roman / max(len(words), 1) >= 0.08:
            return None, "romanised_hi"
        return "en", "en"
    if sc == "dev":
        mr, hi = _count(words, MR_WORDS), _count(words, HI_WORDS)
        if mr > hi:
            return "mr", "mr"
        if hi > mr:
            return "hi", "hi"
        if st in MR_STATES:
            return "mr", "mr"
        if st in HI_STATES:
            return "hi", "hi"
        return None, "ambiguous"
    if sc == "bn":
        has_as_char = "\u09f0" in answer or "\u09f1" in answer   # Assamese ৰ / ৱ
        bn_hits = _count(words, BN_WORDS)
        as_hits = _count(words, AS_WORDS)
        if has_as_char and bn_hits == 0:
            return "as", "as"
        if has_as_char and bn_hits > 0:
            return None, "ambiguous_bn_as"
        if bn_hits > as_hits:
            return "bn", "bn"
        if as_hits > bn_hits:
            return "as", "as"
        if bn_hits > 0:
            return None, "ambiguous_bn_as"
        if st in BN_STATES:
            return "bn", "bn"
        if st in AS_STATES:
            return "as", "as"
        return None, "ambiguous_bn_as"
    if sc in SINGLE_SCRIPT_LANGS:
        return sc, sc
    return None, "other_script"


def answer_lang(answer: str, state: str = "", *, return_ambiguous: bool = False) -> str | None:
    """Heuristic label from script + word lists + state. Not a model.
    None = out of scope (other scripts, romanised Hindi, code-mixed, or ambiguous),
    unless return_ambiguous=True to inspect 'ambiguous' / 'ambiguous_bn_as' / 'ambiguous_code_mixed'.
    """
    lang, detail = detect_answer_lang(answer, state)
    return detail if return_ambiguous else lang


PREFIX = re.compile(r"^\s*(?:farmer\s+(?:is\s+)?(?:asked|asking|needs?|wants?|want|enquir\w*)\s*(?:query|information|info|for|about|on|regarding|to know about)?\s*(?:about|on|regarding|of|for)?\s*|(?:asked|asking|query|information|info)\s+(?:about|on|regarding)\s+|asking\s+about\s+|give\s+(?:me\s+)?information\s+(?:about|on|regarding)\s+|information\s+(?:about|regarding|on)\s+|tell\s+me\s+(?:about\s+)?)", re.I)


FARMER_LEAD = re.compile(r"^\s*farmers?(?:'s|s)?\s+(?:\w+\s+){0,3}?(?:about|on|regarding|for|related to|to know about|information about|query about)\s+", re.I)
MANDI = re.compile(r"mandi|मंडी|bazar price|market price|बाजार भाव|बाज़ार भाव|\bmsp\b|समर्थन मूल्य", re.I)


def strip_prefix(q: str) -> str:
    """Remove call-centre boilerplate like 'Farmer asked about ...' (rule-based)."""
    out = FARMER_LEAD.sub("", PREFIX.sub("", q)).strip(" ?.")
    return out if len(out.split()) >= 2 else q


_KEY_TOKEN = re.compile(r"[\w\u0900-\u0963\u0966-\u0DFF\u200c\u200d]+")


def norm_key(s: str) -> str:
    """Lowercase word tokens joined by spaces. Keeps Indic vowel signs (\\w alone drops them,
    which made different Indic words collide during de-duplication)."""
    return " ".join(_KEY_TOKEN.findall(s.lower()))


SALUTE = re.compile(r"^\s*(?:(?:प्रि(?:य|ये|या)\s*)?(?:श्री\s*मान\s*जी|श्री\s*मान|महोदय(?:\s*जी)?|(?:किसान|किशान)\s*(?:भाईयों|भाईयो|भाइयों|भाई|जी)|कृषक(?:\s*(?:बंधु|बंधू))?|शेतकरी\s*(?:बंधू|बंधु|मित्र))|प्रिय|नमस्कार|dear\s+(?:sir|farmer)|respected\s+sir|sir|kisan\s+(?:ji|bhai))(?![\w\u0900-\u0963\u0966-\u0DFF\u200c\u200d])\s*[,:।!-]*\s*", re.I)   # whole word only: not "किसानों", "प्रियंका", "sirsa"
REFERRAL = re.compile(r"(?:contact|consult|visit|call)\s+(?:your\s+)?(?:nearest\s+)?(?:kvk|krishi vigyan|agri(?:culture)?\s+officer|ado|block|district|veterinary|bank)"
                      r"|संपर्क\s*(?:करें|करे|करा|साधा|करावा)|सम्पर्क\s*(?:करें|करे)|भेट\s*द्या", re.I)
ANS_LEAD = re.compile(r"^\s*(?:information|query|question|details?)\s+(?:regarding|about|on|of)\s+", re.I)
ACRONYMS = {"npk", "dap", "mop", "ssp", "kvk", "ec", "wp", "sc", "sl", "wg", "wdg", "gr", "cs", "od", "ew", "sp", "fs", "zn",
            "znso4", "ppm", "imd", "icar", "atma", "ado", "pm", "msp", "dap", "urea", "b", "n", "p", "k"}
MAX_SAME_ANSWER = 3   # cap records sharing one normalised answer text, per language


def _sentence_case(a: str) -> str:
    """For ALL-CAPS Latin answers: lowercase, keep acronyms and tokens with digits, capitalise sentences."""
    out = []
    for tok in re.split(r"(\s+)", a):
        core = re.sub(r"[^A-Za-z0-9%]", "", tok)
        if not core or any(ch.isdigit() for ch in core) or core.lower() in ACRONYMS - {"urea", "b", "n", "p", "k"}:
            out.append(tok)
        else:
            out.append(tok.lower())
    t = "".join(out)
    return re.sub(r"(^|[.?!]\s+)([a-z])", lambda m: m.group(1) + m.group(2).upper(), t)


# standard_vowels (app/textutil.py): two-character spellings of single vowel letters -> the single letter.
# Browsers draw "अॅ" with a dotted circle ("अ◌ॅसिड"). Display text only: `answer` keeps the original.


def display_answer(q: str, a: str) -> str:
    """Cleaner text for the farmer's screen. The original answer is kept unchanged in `answer`."""
    return standard_vowels(_display_answer(q, a))


def _display_answer(q: str, a: str) -> str:
    d = a.lstrip(" -–—:,.*=>")
    for _ in range(2):                       # "किसान भाई किसान भाई ..." has two
        d = SALUTE.sub("", d, count=1).lstrip(" -–—:,.*=>")
    body = ANS_LEAD.sub("", d)
    qn, bn = norm_key(strip_prefix(q)), norm_key(body)
    if len(qn.split()) >= 4 and bn.startswith(qn):
        n = len(qn.split())
        spans = list(_KEY_TOKEN.finditer(body))
        if len(spans) > n:
            d = body[spans[n].start():].lstrip(" ?:.-,")
    letters = [ch for ch in d if ch.isalpha() and ord(ch) < 0x250]
    if letters and sum(ch.isupper() for ch in letters) > 0.7 * len(letters):
        d = _sentence_case(d)
    if len(d.split()) < 3:
        return a
    return d[:1].upper() + d[1:] if d[:1].isascii() else d


THANK_YOU = re.compile(
    r"thank\s*you\s*for\s*calling|kisan\s*call\s*cent(?:er|re).{0,30}(?:thank|welcome)|"
    r"(?:કિસાન\s*કોલ\s*(?:સેન્ટર|સેંટર).{0,25}(?:કોલ|ફોન)\s*કર(?:વા|્યા|ાવ)|"
    r"કોલ\s*કર(?:વા|્યા)\s*(?:બદલ|બાદલ).{0,25}(?:ધન્યવાદ|આભાર)|"
    r"(?:ધન્યવાદ|આભાર)\s+.{0,30}કિસાન\s*કોલ\s*(?:સેન્ટર|સેંટર)|"
    r"^\W*(?:ધન્યવાદ|આભાર)\W*$|(?:ધન્યવાદ|આભાર)\s*[\.।!]*\s*$)",
    re.I,
)
JUNK_ANS = re.compile(
    r"not sure about|no answer|wrong number|call (?:dropped|disconnected|cut)|disconnected (?:by|due)|"
    r"no response from|test call|blank call|call conference|not clear|not audible|call again|"
    r"^\W*(?:na|nil|no|ok|yes|done)\W*$|" + THANK_YOU.pattern,
    re.I,
)
PRICE_ANS = re.compile(r"(?:रुपये|रुपए|रु\.?|rs\.?|₹)\s*/?\s*(?:(?:प्रति|per)\s*)?(?:क्विंटल|quint\w*|qtl)|(?:क्विंटल|quint\w*|qtl)\s*(?:रुपये|रुपए|rs)"
                       r"|बाजारभाव|बाजार\s*भाव|market\s*rates?|bazar\s*bhav", re.I)


def answer_adds_little(q: str, a: str) -> bool:
    """True when the answer mostly repeats the question (agent typed into the wrong field)."""
    qt, at = norm_key(q).split(), norm_key(a).split()
    if not qt or len(at) < len(qt) or at[:len(qt)] != qt:
        return False
    return len(at) - len(qt) < 3


def is_junk_answer(a: str) -> bool:
    return bool(JUNK_ANS.search(a))


def is_referral_only(a: str) -> bool:
    return bool(REFERRAL.search(a)) and len(a.split()) <= 12 and not re.search(r"\d|[०-९]", a)


def is_template(q: str) -> bool:
    return bool(TEMPLATE.match(q)) or norm_key(q) in GENERIC_Q


# One person's own case (application status, rejection, payment), often with their name: personal data,
# and useless to any other farmer. Names cannot be found in general without a model, so this targets the
# forms seen in the data (15 Dec audit: "MAHAVIR YADAV, आपका आवेदन …", "KALIA status of <NAME>- …").
PERSONAL_I = re.compile(r"(?:आपका|आपके|आपकी|तुमचा|तुमच्या|तुमची|तुमचे)\s+(?:आवेदन|अर्ज|पंजीयन|पंजीकरण|रजिस्ट्रेशन)"
                        r"|\byour\s+(?:application|registration|final\s+verification|beneficiary\s+status)\b"
                        r"|\bapplication\s+(?:no|number|id)\b|आवेदक\s+का\s+नाम|applicant'?s?\s+name", re.I)
PERSONAL_NAME = re.compile(r"^\W*[A-Z]{2,}(?:\s+[A-Z]{2,}){1,3}\s*,?\s*(?:आपका|आपके|आपकी|Your)\b"
                           r"|\bstatus\s+of\s+[A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+){1,3}\s*[-–:]")


def personal_case(q: str, a: str) -> bool:
    return bool(PERSONAL_I.search(a) or PERSONAL_NAME.search(a) or PERSONAL_NAME.search(q))


def is_bad_crop(crop: str) -> bool:
    """Reject missing or numeric-only KCC crop codes like '0', '10702', 'Na', 'NA', 'Unknown'."""
    c = (crop or "").strip()
    if c in ("", "0", "Na", "NA", "Unknown"):
        return True
    if re.search(r"[A-Za-z]{2}", c):
        return False
    # Allow Indic crop names (>=2 Indic letters) and synthetic test labels like "C0" (1 ASCII letter + digits),
    # while rejecting numeric/punctuation-only codes ("0", "10702", "--") and lone symbols ("A", "1A").
    if sum(0x0900 <= ord(ch) <= 0x0D7F and ch.isalpha() for ch in c) >= 2:
        return False
    return not re.fullmatch(r"[A-Za-z]\d+", c)


def keep_record(q: str, a: str, qtype: str, category: str, crop: str | None = None) -> bool:
    if not q or not a or is_template(q):
        return False
    if crop is not None and is_bad_crop(crop):
        return False
    if qtype.strip().lower() == "weather" or category.strip().lower() == "weather":
        return False
    if WEATHER.search(q) or WEATHER.search(a[:200]):
        return False
    if MANDI.search(a[:120]) or re.search(r"\bprice\b|\brates? of\b|market\s*rates?|भाव|दाम", q, re.I):
        return False
    if is_referral_only(a) or is_junk_answer(a) or THANK_YOU.search(q) or PRICE_ANS.search(a) or answer_adds_little(q, a):
        return False
    nq, na = len(q.split()), len(a.split())
    if nq < 3 or nq > 40 or na < 4 or na > 120:
        return False
    if a.count("?") > 0.15 * len(a) or q.count("?") > 0.3 * len(q) + 1:   # text lost in encoding
        return False
    if sum(ch.isdigit() for ch in q) > len(q) * 0.3:
        return False
    if script_of(q) not in KEEP_Q_SCRIPTS:
        return False
    return True


def place(s) -> str:
    """State/district label: spaces trimmed and collapsed, Title Case. Same rule as scripts/aggregate_calls.py
    so the board can join corpus records with call counts ('Y S R ' was a mismatch, 15 Dec)."""
    return " ".join(str(s or "").split()).title()


def _h(s: str) -> int:
    """8-byte hash for de-duplication sets (keeps memory small on 17M rows)."""
    return int.from_bytes(hashlib.blake2b(s.encode("utf-8"), digest_size=8).digest(), "big")


def build(rows, seed: int = 7, quota: dict | None = None, heldout_per_lang: int | None = None,
          reservoir: int = 200_000, keep_call_id: bool = False):
    """rows: iterable of dicts (streamed). Returns (corpus, heldout, stats).

    Every accepted record goes through a per-language reservoir sample (Algorithm R),
    so memory stays bounded and the kept records are a uniform random sample of all
    accepted records, whatever order the input parts come in.
    """
    quota = quota or QUOTA
    held_n = HELDOUT_PER_LANG if heldout_per_lang is None else heldout_per_lang
    rng = random.Random(seed)
    stats = Counter()
    years, states = Counter(), Counter()
    seen_pair, seen_q, seen_e = set(), set(), set()
    res, n_acc, same_ans = defaultdict(list), Counter(), Counter()
    for r in rows:
        stats["input"] += 1
        if int(r.get("year") or 0) < MIN_YEAR:
            stats["drop_old"] += 1
            continue
        q, a = clean_text(r["QueryText"]), clean_text(r["KccAns"])
        if not keep_record(q, a, str(r.get("QueryType", "")), str(r.get("Category", ""))):
            stats["drop_quality"] += 1
            continue
        lang, lang_detail = detect_answer_lang(a, str(r.get("StateName", "")))
        if lang is None:
            stats["drop_other_script"] += 1
            stats[f"drop_lang_{lang_detail}"] += 1
            continue
        q, nq = mask_pii(q)
        a, na = mask_pii(a)
        if na + nq > 0:               # contact details (often with names): drop the whole record
            stats["drop_pii"] += 1
            continue
        if personal_case(q, a):
            stats["drop_personal_case"] += 1
            continue
        crop = str(r.get("Crop", "")).strip()
        if is_bad_crop(crop):
            stats["drop_bad_crop"] += 1
            continue
        pair = _h(norm_key(q) + "|" + norm_key(a))
        if pair in seen_pair:
            stats["drop_dup_pair"] += 1
            continue
        seen_pair.add(pair)
        qs = norm_key(strip_prefix(q))
        qk = _h(qs + "|" + lang)
        if qk in seen_q:
            stats["drop_dup_question"] += 1
            continue
        seen_q.add(qk)
        ek = _h(qs + "|" + crop.lower())
        if ek in seen_e:
            stats["drop_dup_embed_text"] += 1
            continue
        seen_e.add(ek)
        ak = _h(norm_key(a) + "|" + lang)
        if same_ans[ak] >= MAX_SAME_ANSWER:
            stats["drop_answer_repeat_cap"] += 1
            continue
        same_ans[ak] += 1
        item = {"question": q, "answer": a, "answer_lang": lang, "crop": crop,
                "query_type": str(r.get("QueryType", "")).strip(),
                "state": place(r.get("StateName")), "district": place(r.get("DistrictName")),
                "date": str(r.get("CreatedOn", ""))[:10]}
        if keep_call_id and r.get("KCCCallID") is not None:
            item["kcc_call_id"] = r["KCCCallID"]
        n_acc[lang] += 1
        bucket = res[lang]
        if len(bucket) < reservoir:
            bucket.append(item)
        else:
            j = rng.randrange(n_acc[lang])
            if j < reservoir:
                bucket[j] = item
    corpus_by, heldout = {}, []
    for lang, qn in quota.items():
        items = res[lang]
        rng.shuffle(items)
        cap = max(1, int((qn + held_n) * MAX_CROP_SHARE))
        per_crop, picked = Counter(), []
        for it in items:
            if per_crop[it["crop"]] >= cap:
                continue
            per_crop[it["crop"]] += 1
            picked.append(it)
            if len(picked) >= qn + held_n:
                break
        stats[f"available_{lang}"] = n_acc[lang]
        stats[f"short_of_quota_{lang}"] = max(0, qn + held_n - len(picked))
        heldout += picked[:held_n]
        corpus_by[lang] = picked[held_n:]
    # Round-robin order: any prefix of the corpus stays language-balanced, so we can embed
    # only the first N records if the API turns out to be slow.
    corpus, k = [], 0
    while any(k < len(v) for v in corpus_by.values()):
        for lang in quota:
            if k < len(corpus_by[lang]):
                corpus.append(corpus_by[lang][k])
        k += 1
    for i, it in enumerate(corpus):
        it["id"] = f"kcc{i:06d}"
        it["embed_text_q"] = strip_prefix(it["question"])
        it["embed_text"] = f'{it["crop"]}: {it["embed_text_q"]}'
        it["answer_display"] = display_answer(it["question"], it["answer"])
        years[it["date"][:4]] += 1
        states[it["state"]] += 1
    for i, it in enumerate(heldout):
        it["id"] = f"held{i:05d}"
        it["answer_display"] = display_answer(it["question"], it["answer"])
    stats["corpus"], stats["heldout"] = len(corpus), len(heldout)
    out = dict(stats)
    out["corpus_by_lang"] = {l: len(v) for l, v in corpus_by.items()}
    out["corpus_years"] = dict(sorted(years.items()))
    out["corpus_top_states"] = dict(states.most_common(12))
    return corpus, heldout, out


RENAME = {"_Year": "year", "_Month": "month"}
DROP_COLS = {"KCCCallID", "_StateCD", "_DistrictCd", "BlockName"}   # call IDs / codes / block: not needed


def iter_rows(*srcs: str, keep_call_id: bool = False):
    """Stream rows from parquet files and/or directories of parquet parts, in the order given."""
    import pyarrow.parquet as pq
    drop_cols = DROP_COLS - {"KCCCallID"} if keep_call_id else DROP_COLS
    files = []
    for src in srcs:
        p = Path(src)
        files += sorted(p.glob("*.parquet")) if p.is_dir() else [p]
    for n, f in enumerate(files, 1):
        t = pq.read_table(f)
        t = t.rename_columns([RENAME.get(c, c) for c in t.column_names])
        keep = [c for c in t.column_names if c not in drop_cols]
        for r in t.select(keep).to_pylist():
            yield r
        if n % 100 == 0:
            print(f"  read {n}/{len(files)} files", file=sys.stderr, flush=True)


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("src", nargs="+", help="parquet files or directories of parquet parts")
    ap.add_argument("--out", required=True)
    ap.add_argument("--per-lang", type=int, default=None, help="corpus records per answer language")
    ap.add_argument("--heldout", type=int, default=HELDOUT_PER_LANG, help="held-out records per language")
    ap.add_argument("--source-name", default="")
    ap.add_argument("--keep-call-id", action="store_true", help="preserve KCCCallID provenance as kcc_call_id on kept records")
    a = ap.parse_args()
    quota = {l: a.per_lang for l in QUOTA} if a.per_lang else QUOTA
    corpus, heldout, stats = build(iter_rows(*a.src, keep_call_id=a.keep_call_id), quota=quota,
                                   heldout_per_lang=a.heldout, keep_call_id=a.keep_call_id)
    stats["source"] = a.source_name or " + ".join(a.src)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for name, items in (("corpus.jsonl", corpus), ("heldout.jsonl", heldout)):
        with (out / name).open("w", encoding="utf-8") as f:
            for it in items:
                f.write(json.dumps(it, ensure_ascii=False) + "\n")
    (out / "clean_stats.json").write_text(json.dumps(stats, indent=1, ensure_ascii=False))
    print(json.dumps(stats, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()

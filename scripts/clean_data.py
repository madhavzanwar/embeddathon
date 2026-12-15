"""Clean the KCC records into data/corpus.jsonl (+ data/heldout.jsonl for evaluation).

Rule-based only (no model). Input: parquet with the KCC schema
(StateName, DistrictName, BlockName, Season, Sector, Category, Crop, QueryType,
QueryText, KccAns, CreatedOn, year, month).

Usage: python scripts/clean_data.py data/raw/kcc_mirror.parquet data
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

HELPLINE = re.compile(r"1800[\s-]?180[\s-]?1551")
PHONE = re.compile(r"(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}(?!\d)")
LONGNUM = re.compile(r"(?<!\d)\d[\d\s-]{8,}\d(?!\d)|(?<!\d)\d{8,}(?!\d)")
REGNO = re.compile(r"(?<![A-Za-z])[A-Z]{2}\d{8,}(?!\d)")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
URL = re.compile(r"https?://\S+|www\.\S+")
TEMPLATE = re.compile(r"^\s*farmer\s+asked\s+(?:query\s+)?(?:on|about)\s+\w+\s*\??\s*$", re.I)
GENERIC_Q = {"agri info", "agri information", "information", "query", "test", "hello", "hi", "info", "other"}
WEATHER = re.compile(r"weather|forecast|rainfall|हवामान|मौसम|वर्षा|तापमान|पाऊस", re.I)

# target mix of the final corpus (per answer language)
QUOTA = {"mr": 2500, "hi": 2500, "en": 3000}
HELDOUT_PER_LANG = 100
MAX_CROP_SHARE = 0.12   # no single crop above 12% of a language bucket
MIN_YEAR = 2012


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


def script_of(s: str) -> str:
    c = Counter()
    for ch in s:
        if not ch.isalpha():
            continue
        o = ord(ch)
        if 0x900 <= o <= 0x97F:
            c["dev"] += 1
        elif o < 0x250:
            c["lat"] += 1
        else:
            c["oth"] += 1
    return c.most_common(1)[0][0] if c else "none"


# Word lists (rule-based, no model) to tell Marathi / Hindi / romanised Hindi from English.
MR_WORDS = set("आहे आहेत करा करावी करावे करावा नियंत्रणासाठी पाण्यात पाण्यातून लिटर ग्रॅम फवारणी फवारावे आणि किंवा साठी मध्ये येत्या तुमच्या शेतकरी पिकावर पिकात घ्या द्यावे".split())
HI_WORDS = set("है हैं करें करे में का की के से को लिए और या पर किसान फसल छिड़काव डालें दें करना होता चाहिए प्रति".split())
ROMAN_HI = set("kare karen karein ke ki ka ko me mein se hai hain kisan ji dawa dava pani paani chidkav chhidkav hisab liye lie fasal khad mitti bhai aur ya par nahi hota kar karna dalen dale ghol mishran matra".split())


def _count(words: list[str], vocab: set[str]) -> int:
    return sum(1 for w in words if w in vocab)


def answer_lang(answer: str, state: str) -> str | None:
    """Heuristic label from script + word lists + state. Not a model. None = out of scope
    (other scripts, or romanised Hindi, which would be mislabelled English)."""
    sc = script_of(answer)
    words = re.findall(r"[\w\u0900-\u097F]+", answer.lower())
    if sc == "lat":
        roman = _count(words, ROMAN_HI)
        return None if roman >= 2 and roman / max(len(words), 1) >= 0.08 else "en"
    if sc == "dev":
        mr, hi = _count(words, MR_WORDS), _count(words, HI_WORDS)
        if mr > hi:
            return "mr"
        if hi > mr:
            return "hi"
        return "mr" if state.strip().upper() in {"MAHARASHTRA", "GOA"} else "hi"
    return None


PREFIX = re.compile(r"^\s*(?:farmer\s+(?:is\s+)?(?:asked|asking|needs?|wants?|want|enquir\w*)\s*(?:query|information|info|for|about|on|regarding|to know about)?\s*(?:about|on|regarding|of|for)?\s*|(?:asked|asking|query|information|info)\s+(?:about|on|regarding)\s+|asking\s+about\s+|give\s+(?:me\s+)?information\s+(?:about|on|regarding)\s+|information\s+(?:about|regarding|on)\s+|tell\s+me\s+(?:about\s+)?)", re.I)


FARMER_LEAD = re.compile(r"^\s*farmers?(?:'s|s)?\s+(?:\w+\s+){0,3}?(?:about|on|regarding|for|related to|to know about|information about|query about)\s+", re.I)
MANDI = re.compile(r"mandi|मंडी|bazar price|market price|बाजार भाव|बाज़ार भाव|\bmsp\b|समर्थन मूल्य", re.I)


def strip_prefix(q: str) -> str:
    """Remove call-centre boilerplate like 'Farmer asked about ...' (rule-based)."""
    out = FARMER_LEAD.sub("", PREFIX.sub("", q)).strip(" ?.")
    return out if len(out.split()) >= 2 else q


def norm_key(s: str) -> str:
    return re.sub(r"[^\w]+", " ", s.lower()).strip()


def is_template(q: str) -> bool:
    return bool(TEMPLATE.match(q)) or norm_key(q) in GENERIC_Q


def keep_record(q: str, a: str, qtype: str, category: str) -> bool:
    if not q or not a or is_template(q):
        return False
    if qtype.strip().lower() == "weather" or category.strip().lower() == "weather":
        return False
    if WEATHER.search(q) or WEATHER.search(a[:200]):
        return False
    if MANDI.search(a[:120]) or re.search(r"\bprice\b|\brate of\b|भाव|दाम", q, re.I):
        return False
    nq, na = len(q.split()), len(a.split())
    if nq < 3 or nq > 40 or na < 4 or na > 120:
        return False
    if a.count("?") > 0.15 * len(a) or q.count("?") > 0.3 * len(q) + 1:   # text lost in encoding
        return False
    if sum(ch.isdigit() for ch in q) > len(q) * 0.3:
        return False
    if script_of(q) != "lat" and script_of(q) != "dev":
        return False
    return True


def build(rows, seed: int = 7):
    """rows: iterable of dicts. Returns (corpus, heldout, stats)."""
    stats = Counter()
    seen_pair, seen_q = set(), set()
    buckets = defaultdict(list)
    for r in rows:
        stats["input"] += 1
        if int(r.get("year") or 0) < MIN_YEAR:
            stats["drop_old"] += 1
            continue
        q, a = clean_text(r["QueryText"]), clean_text(r["KccAns"])
        if not keep_record(q, a, str(r.get("QueryType", "")), str(r.get("Category", ""))):
            stats["drop_quality"] += 1
            continue
        lang = answer_lang(a, str(r.get("StateName", "")))
        if lang is None:
            stats["drop_other_script"] += 1
            continue
        q, nq = mask_pii(q)
        a, na = mask_pii(a)
        if na + nq > 0:               # contact details (often with names): drop the whole record
            stats["drop_pii"] += 1
            continue
        pair = hashlib.sha1((norm_key(q) + "|" + norm_key(a)).encode()).hexdigest()
        if pair in seen_pair:
            stats["drop_dup_pair"] += 1
            continue
        seen_pair.add(pair)
        qk = norm_key(strip_prefix(q)) + "|" + lang
        if qk in seen_q:
            stats["drop_dup_question"] += 1
            continue
        seen_q.add(qk)
        buckets[lang].append({
            "question": q, "answer": a, "answer_lang": lang,
            "crop": str(r.get("Crop", "")).strip(), "query_type": str(r.get("QueryType", "")).strip(),
            "state": str(r.get("StateName", "")).title(), "district": str(r.get("DistrictName", "")).title(),
            "date": str(r.get("CreatedOn", ""))[:10],
        })
    rng = random.Random(seed)
    corpus, heldout = [], []
    for lang, quota in QUOTA.items():
        items = buckets[lang]
        rng.shuffle(items)
        cap = max(1, int((quota + HELDOUT_PER_LANG) * MAX_CROP_SHARE))
        per_crop, picked = Counter(), []
        for it in items:
            if per_crop[it["crop"]] >= cap:
                continue
            per_crop[it["crop"]] += 1
            picked.append(it)
            if len(picked) >= quota + HELDOUT_PER_LANG:
                break
        stats[f"available_{lang}"] = len(items)
        heldout += picked[:HELDOUT_PER_LANG]
        corpus += picked[HELDOUT_PER_LANG:]
    seen_e, uniq = set(), []
    for it in corpus:
        k = norm_key(strip_prefix(it["question"])) + "|" + it["crop"].lower()
        if k in seen_e:
            stats["drop_dup_embed_text"] += 1
            continue
        seen_e.add(k)
        uniq.append(it)
    corpus = uniq
    for i, it in enumerate(corpus):
        it["id"] = f"kcc{i:05d}"
        it["embed_text_q"] = strip_prefix(it["question"])
        it["embed_text"] = f'{it["crop"]}: {it["embed_text_q"]}'
    for i, it in enumerate(heldout):
        it["id"] = f"held{i:04d}"
    stats["corpus"], stats["heldout"] = len(corpus), len(heldout)
    return corpus, heldout, dict(stats)


def main(src: str, outdir: str) -> None:
    import pandas as pd
    df = pd.read_parquet(src)
    corpus, heldout, stats = build(df.to_dict("records"))
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    for name, items in (("corpus.jsonl", corpus), ("heldout.jsonl", heldout)):
        with (out / name).open("w", encoding="utf-8") as f:
            for it in items:
                f.write(json.dumps(it, ensure_ascii=False) + "\n")
    (out / "clean_stats.json").write_text(json.dumps(stats, indent=1))
    print(json.dumps(stats, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
